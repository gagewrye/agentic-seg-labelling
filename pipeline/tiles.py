"""Step 1, tiles: cut square tiles out of the imagery.

  python -m pipeline tiles -c config.yaml

tiles.mode
  grid    every tile on a grid of tile-size steps that lies fully inside an image and has at most tiles.max_nodata of
          empty pixels; tiles.max_tiles of them at random (seeded) if set.
  random  tiles.per_image random crops per image (seeded).
  list    the crops listed in tiles.list, a csv with columns tile, image, x, y (image relative to imagery.folder),
          for example the output of examples/openearthmap/select_tiles.py.
Tile names are neutral (T001, ...) when tiles.names is "neutral", so nothing in the labellers' folder names the source;
otherwise <image stem>_<x>_<y>.

Writes <output>/tiles/<tile>_crop.png (the tile at native resolution) and <output>/reference/key.csv (tile, image, x,
y, pixel size). If a reference is configured, the crop of the reference raster goes to <output>/reference/<tile>.npy.
The reference folder is never shown to labellers or editors."""
import csv
import warnings
from pathlib import Path

import numpy as np
import rasterio
from rasterio.errors import NotGeoreferencedWarning
from rasterio.windows import Window
from PIL import Image

warnings.filterwarnings("ignore", category=NotGeoreferencedWarning)


def images(cfg):
    root = cfg.path(cfg["imagery"]["folder"])
    pats = cfg["imagery"].get("pattern", "*.tif")
    pats = [pats] if isinstance(pats, str) else pats
    return root, sorted({p for pat in pats for p in root.glob(pat)})


def reference_path(cfg, rel):
    ref = cfg.get("reference")
    if not ref:
        return None
    rel = str(rel).replace("\\", "/")
    for a, b in ref.get("replace", []):
        rel = rel.replace(a, b)
    p = cfg.path(ref["folder"]) / rel
    return p if p.exists() else None


def pixel_size(src):
    if src.crs is not None and src.crs.is_projected:
        return abs(src.transform.a)
    return None


def nodata_share(src, win):
    m = src.read_masks(1, window=win)
    data = src.read(window=win)
    return float(((m == 0) | (data.sum(0) == 0)).mean())


def run(cfg, args):
    T = cfg["tiles"]["size"]; mode = cfg["tiles"].get("mode", "grid"); seed = cfg["tiles"].get("seed", 0)
    rng = np.random.default_rng(seed); root, ims = images(cfg)
    crops = []                                    # (tile name or None, image path, x, y)
    if mode == "list":
        for r in csv.DictReader(open(cfg.path(cfg["tiles"]["list"]))):
            crops.append((r["tile"], root / r["image"], int(r["x"]), int(r["y"])))
    else:
        for p in ims:
            with rasterio.open(p) as src:
                H, W = src.height, src.width
                if H < T or W < T:
                    continue
                if mode == "random":
                    for _ in range(cfg["tiles"].get("per_image", 1)):
                        crops.append((None, p, int(rng.integers(0, W - T + 1)), int(rng.integers(0, H - T + 1))))
                else:
                    mx = cfg["tiles"].get("max_nodata", 0.01)
                    for y in range(0, H - T + 1, T):
                        for x in range(0, W - T + 1, T):
                            if nodata_share(src, Window(x, y, T, T)) <= mx:
                                crops.append((None, p, x, y))
        n = cfg["tiles"].get("max_tiles")
        if n and len(crops) > n:
            crops = [crops[i] for i in sorted(rng.choice(len(crops), n, replace=False))]
    d, rd = cfg.tiles_dir, cfg.ref_dir
    d.mkdir(parents=True, exist_ok=True); rd.mkdir(parents=True, exist_ok=True)
    if (rd / "key.csv").exists() and not args.overwrite:
        raise SystemExit("tiles exist already (pass --overwrite)")
    bands = cfg["imagery"].get("bands", [1, 2, 3]); key = []
    for k, (name, p, x, y) in enumerate(crops):
        if name is None:
            name = f"T{k + 1:03d}" if cfg["tiles"].get("names", "neutral") == "neutral" else f"{p.stem}_{x}_{y}"
        with rasterio.open(p) as src:
            rgb = np.moveaxis(src.read(bands, window=Window(x, y, T, T)), 0, -1)
            res = pixel_size(src)
        if rgb.dtype != np.uint8:                 # stretch other data types to 8 bit for viewing (2-98 percentile)
            lo, hi = np.percentile(rgb, [2, 98]); rgb = np.clip((rgb - lo) / max(hi - lo, 1e-9) * 255, 0, 255).astype(np.uint8)
        Image.fromarray(np.ascontiguousarray(rgb)).save(d / f"{name}_crop.png")
        rel = p.relative_to(root).as_posix(); rp = reference_path(cfg, rel)
        if rp is not None:
            with rasterio.open(rp) as r:
                np.save(rd / f"{name}.npy", r.read(1, window=Window(x, y, T, T)))
        key.append([name, rel, x, y, res if res is not None else ""])
        print(name, rel, x, y, flush=True)
    with open(rd / "key.csv", "w", newline="") as f:
        csv.writer(f).writerows([["tile", "image", "x", "y", "res_m"]] + key)
    print(len(key), "tiles ->", d)
