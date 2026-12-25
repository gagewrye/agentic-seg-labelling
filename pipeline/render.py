"""Step 3, render: the three pictures and the tile file a labeller is given.

  python -m pipeline render -c config.yaml

Per tile, into <output>/tiles/:
  <tile>_rgb.png       the tile enlarged render.enlarge times (plain picture; outlines hide small things)
  <tile>_patches.png   the same with patch outlines (yellow on black) and patch numbers at each patch's inner centre;
                       white numbers are to be labelled, cyan numbers were pre-labelled by an auto rule
  <tile>_context.png   a wider view with the tile boxed in white: the whole source image (render.context: image), or a
                       window of render.context_px around the tile (render.context: window); render.context_out px wide
  <tile>.json          {"tile", "size", "enlarged", "patches": [...], "auto": {id: code}}; per patch its id, centre x, y
                       in the enlarged picture, area_px (and area_m2 when the pixel size is known), the SAM 3 hints
                       (sam3, sam3_water_pct) when SAM 3 ran, and the raster hints of the config
  <tile>_all.json      every patch, auto ones included
and index.json (tile, n_patches, n_auto, n_objects).

Raster hints (config `hints`, optional): a GeoTIFF warped onto the tile, summarised per patch by stat = mean, median,
share_above (percent of the patch at or above `threshold`) or majority (most common value, shown through `names`).
Auto rules (config `auto_rules`, optional): a patch whose hints meet every test of a rule gets the rule's code and is not
sent to a labeller. Audit hints and rules against the picture before trusting them (see ORCHESTRATION.md)."""
import csv
import json
import operator

import numpy as np
import rasterio
from PIL import Image, ImageDraw, ImageFont
from rasterio.warp import Resampling, reproject
from rasterio.windows import Window
from scipy import ndimage as ndi

OPS = {"==": operator.eq, "!=": operator.ne, ">=": operator.ge, "<=": operator.le, ">": operator.gt, "<": operator.lt}


def font(size=17):
    for f in ("arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except Exception:
            pass
    return ImageFont.load_default()


def raster_hints(cfg, src, x, y, T, pm):
    out = {}
    if not cfg.get("hints") or src.crs is None:
        return out
    tt = src.window_transform(Window(x, y, T, T))
    for h in cfg["hints"]:
        with rasterio.open(cfg.path(h["path"])) as r:
            a = np.zeros((T, T), np.float32)
            how = Resampling.nearest if h.get("stat") == "majority" else Resampling[h.get("resampling", "bilinear")]
            reproject(rasterio.band(r, h.get("band", 1)), a, dst_transform=tt, dst_crs=src.crs, resampling=how)
        vals = {}
        for v in range(1, int(pm.max()) + 1):
            m = a[pm == v]
            if h["stat"] == "mean": vals[v] = round(float(m.mean()), 2)
            elif h["stat"] == "median": vals[v] = round(float(np.median(m)), 1)
            elif h["stat"] == "share_above": vals[v] = int(round(100 * float((m >= h["threshold"]).mean())))
            elif h["stat"] == "majority":
                k = int(np.bincount(m.astype(np.int64).clip(0)).argmax()); vals[v] = h.get("names", {}).get(k, k)
        out[h["name"]] = vals
    return out


def auto_code(cfg, q):
    for rule in cfg.get("auto_rules") or []:
        if all(k in q and OPS[op](q[k], val) for k, op, val in rule["when"]):
            return rule["code"]
    return None


def context(cfg, src, x, y, T, bands):
    mode, W = cfg.get("render.context", "image"), cfg.get("render.context_out", 768)
    if mode == "window":
        C = cfg.get("render.context_px", 2048); x0, y0 = x + T // 2 - C // 2, y + T // 2 - C // 2
        a = np.moveaxis(src.read(bands, window=Window(x0, y0, C, C), boundless=True, fill_value=0), 0, -1); f = W / C
        box = [(x - x0) * f, (y - y0) * f, (x - x0 + T) * f, (y - y0 + T) * f]
    else:
        H, Wd = src.height, src.width; f = W / max(H, Wd)       # whole image: for image files of a few thousand px
        a = np.moveaxis(src.read(bands), 0, -1)
        box = [x * f, y * f, (x + T) * f, (y + T) * f]
    if a.dtype != np.uint8:
        lo, hi = np.percentile(a, [2, 98]); a = np.clip((a - lo) / max(hi - lo, 1e-9) * 255, 0, 255).astype(np.uint8)
    ci = Image.fromarray(np.ascontiguousarray(a))
    ci = ci.resize((W, W) if mode == "window" else (int(Wd * f), int(H * f)), Image.LANCZOS)
    ImageDraw.Draw(ci).rectangle(box, outline=(255, 255, 255), width=2)
    return ci


def run(cfg, args):
    d = cfg.tiles_dir; E = cfg.get("render.enlarge", 3); fnt = font(); bands = cfg["imagery"].get("bands", [1, 2, 3])
    root = cfg.path(cfg["imagery"]["folder"]); index = []
    for r in csv.DictReader(open(cfg.ref_dir / "key.csv")):
        t, x, y = r["tile"], int(r["x"]), int(r["y"]); res = float(r["res_m"]) if r["res_m"] else None
        pm = np.load(d / f"{t}_patches.npy"); T = pm.shape[0]
        ob = json.loads((d / f"{t}_objects.json").read_text()); kinds, water = ob["kinds"], ob["water_pct"]
        sam3 = cfg.get("patches.sam3.enabled", False)
        rgb = np.asarray(Image.open(d / f"{t}_crop.png").convert("RGB")); up = Image.fromarray(rgb).resize((T * E, T * E), Image.LANCZOS)
        with rasterio.open(root / r["image"]) as src:
            rh = raster_hints(cfg, src, x, y, T, pm)
            context(cfg, src, x, y, T, bands).save(d / f"{t}_context.png")
        pmu = np.repeat(np.repeat(pm, E, 0), E, 1); edge = (pmu != np.roll(pmu, 1, 0)) | (pmu != np.roll(pmu, 1, 1))
        ov = np.array(up); ov[ndi.binary_dilation(edge)] = (0, 0, 0); ov[edge] = (255, 255, 0)
        ovi = Image.fromarray(ov); dr = ImageDraw.Draw(ovi); patches = []
        for v in range(1, int(pm.max()) + 1):
            m = pm == v
            if not m.any():
                continue
            dist = ndi.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]; cy, cx = np.unravel_index(dist.argmax(), dist.shape)
            q = dict(id=v, x=int(cx * E), y=int(cy * E), area_px=int(m.sum()))
            if res:
                q["area_m2"] = round(float(m.sum()) * res * res, 1)
            if sam3:
                q["sam3"] = kinds.get(str(v), "none"); q["sam3_water_pct"] = water.get(str(v), 0)
            for name, vals in rh.items():
                q[name] = vals[v]
            au = auto_code(cfg, q)
            if au:
                q["auto"] = au
            patches.append(q)
            dr.text((cx * E, cy * E), str(v), fill=(0, 255, 255) if au else (255, 255, 255), font=fnt, anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0))
        ovi.save(d / f"{t}_patches.png"); up.save(d / f"{t}_rgb.png")
        (d / f"{t}.json").write_text(json.dumps(dict(tile=t, size=T, enlarged=E, patches=[q for q in patches if "auto" not in q],
                                                    auto={str(q["id"]): q["auto"] for q in patches if "auto" in q}), indent=1))
        (d / f"{t}_all.json").write_text(json.dumps(patches))
        index.append(dict(tile=t, n_patches=len(patches), n_auto=sum("auto" in q for q in patches), n_objects=len(kinds)))
        print(t, len(patches), "patches", index[-1]["n_auto"], "auto", flush=True)
    (d / "index.json").write_text(json.dumps(index, indent=1))
