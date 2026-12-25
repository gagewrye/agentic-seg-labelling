"""Step 8b, rasters: write the regularised labels as label rasters.

  python -m pipeline rasters -c config.yaml [--tag "guideline v2, Opus labellers"]

For each source image that is a georeferenced GeoTIFF, into <output>/rasters/:
  <image stem>_labels.tif   parent class: value = position in the config's parent list + 1, 0 = no label (outside the
                            labelled tiles, and patches left in an ignore or unsure code); palette; class names in the
                            CLASSES tag
  <image stem>_fine.tif     the code: value = position in the config's code list + 1, 0 = no label; CODES tag
  tiles.geojson             outlines of the labelled tiles (in each image's CRS, one feature per tile)
For images without georeferencing (PNG, JPG), the same two layers per tile as <tile>_labels.png and <tile>_fine.png
(palette PNGs). Runs on <tile>_fine_reg.npy, so run regularise first. Record the --tag (guideline version, labeller
model, patch settings): label rasters are only comparable within one version."""
import csv
import json
from collections import defaultdict

import numpy as np
import rasterio
from PIL import Image
from rasterio.enums import ColorInterp, Resampling
from rasterio.windows import Window

from .common import hex_rgb


def run(cfg, args):
    d = cfg.tiles_dir; out = cfg.out / "rasters"; out.mkdir(parents=True, exist_ok=True); root = cfg.path(cfg["imagery"]["folder"])
    codes = cfg.codes; parents = cfg.parents
    lut_p = np.zeros(len(codes) + 1, np.uint8); lut_f = np.zeros(len(codes) + 1, np.uint8)
    for i, c in enumerate(codes):
        if c in cfg.ignore or c in cfg.unsure:
            continue
        lut_f[i + 1] = i + 1; par = cfg.parent_of.get(c)
        lut_p[i + 1] = parents.index(par) + 1 if par in parents else 0
    col_f = {i + 1: hex_rgb(c.get("colour", "#888888")) for i, c in enumerate(cfg["codes"])}
    col_p = {i + 1: hex_rgb(cfg.parent_colour.get(p, "#888888")) for i, p in enumerate(parents)}
    by_img = defaultdict(list)
    for r in csv.DictReader(open(cfg.ref_dir / "key.csv")):
        if (d / f"{r['tile']}_fine_reg.npy").exists():
            by_img[r["image"]].append(r)
    tag = args.tag or ""; feats = []
    for rel, rs in by_img.items():
        with rasterio.open(root / rel) as img:
            geo = img.crs is not None
            if not geo:
                for r in rs:
                    F = np.load(d / f"{r['tile']}_fine_reg.npy")
                    for name, lut, col in (("labels", lut_p, col_p), ("fine", lut_f, col_f)):
                        im = Image.fromarray(lut[F].astype(np.uint8), "P"); pal = [0, 0, 0] * 256
                        for v, c in col.items():
                            pal[3 * v:3 * v + 3] = c
                        im.putpalette(pal); im.save(out / f"{r['tile']}_{name}.png")
                continue
            prof = dict(driver="GTiff", height=img.height, width=img.width, count=1, dtype="uint8", crs=img.crs, transform=img.transform,
                        tiled=True, blockxsize=256, blockysize=256, compress="deflate", nodata=0)
            stem = rel.replace("\\", "/").rsplit("/", 1)[-1].rsplit(".", 1)[0]
            with rasterio.open(out / f"{stem}_labels.tif", "w", **prof) as o8, rasterio.open(out / f"{stem}_fine.tif", "w", **prof) as of:
                for r in rs:
                    F = np.load(d / f"{r['tile']}_fine_reg.npy"); x, y = int(r["x"]), int(r["y"]); T = F.shape[0]; w = Window(x, y, T, T)
                    o8.write(lut_p[F], 1, window=w); of.write(lut_f[F], 1, window=w)
                    x0, y0 = img.transform * (x, y); x1, y1 = img.transform * (x + T, y + T)
                    feats.append(dict(type="Feature", properties=dict(tile=r["tile"], image=stem, crs=str(img.crs)),
                                      geometry=dict(type="Polygon", coordinates=[[[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]])))
                o8.write_colormap(1, {0: (0, 0, 0, 0), **{v: c + (255,) for v, c in col_p.items()}}); o8.colorinterp = [ColorInterp.palette]
                of.write_colormap(1, {0: (0, 0, 0, 0), **{v: c + (255,) for v, c in col_f.items()}}); of.colorinterp = [ColorInterp.palette]
                o8.update_tags(CLASSES=json.dumps({i + 1: p for i, p in enumerate(parents)}), source=f"agent labels; value = class + 1, 0 = no label; {tag}")
                of.update_tags(CODES=json.dumps({i + 1: c for i, c in enumerate(codes)}), source=f"agent labels, codes; value = code + 1, 0 = no label; {tag}")
                if min(img.height, img.width) >= 1024:
                    for o in (o8, of):
                        o.build_overviews([2, 4, 8, 16], Resampling.nearest)
    (out / "tiles.geojson").write_text(json.dumps(dict(type="FeatureCollection", features=feats)))
    print("rasters ->", out, "|", sum(len(v) for v in by_img.values()), "tiles from", len(by_img), "images")
