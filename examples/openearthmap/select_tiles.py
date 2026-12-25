"""Pick the OpenEarthMap tiles of the public test: one random 512 px crop of one image per region, validation split.

usage: python select_tiles.py <OpenEarthMap_wo_xBD folder> <out csv> [n_tiles=48] [seed=0]

Same draw as the script that built the test: the regions' images are shuffled with numpy's default_rng(seed), one image
per region is taken (a second per region only if more tiles than regions are asked for), and a random crop is drawn per
image in that order. Images smaller than the tile are skipped but keep their tile number, so numbering can have gaps
(the development set has no T026). Tiles get neutral names (T001, ...) so nothing in the labeller's folder names the
source image. The csv (tile, image, x, y) is the input of `python -m pipeline tiles` (tiles.mode: list); keep it out
of the labellers' folder, since it names the source images.

The public test used seed 0 for the development set (47 tiles after one skip) and seed 1 for the held-out set (48)."""
import csv
import sys
from pathlib import Path

import numpy as np
import rasterio

T = 512
oem, out = Path(sys.argv[1]), Path(sys.argv[2])
N = int(sys.argv[3]) if len(sys.argv) > 3 else 48
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 0
rng = np.random.default_rng(seed)
region = lambda n: n.rsplit("_", 1)[0]
names = [n for n in (oem / "val.txt").read_text().split()
         if (oem / region(n) / "images" / n).exists() and (oem / region(n) / "labels" / n).exists()]
by = {}
for n in rng.permutation(names):
    by.setdefault(region(n), []).append(str(n))
order = [by[r][k] for k in range(3) for r in sorted(by) if len(by[r]) > k]
picks = [order[i] for i in rng.permutation(min(len(order), len(by)))][:N] if N <= len(by) else order[:N]
rows = []
for k, n in enumerate(picks):
    with rasterio.open(oem / region(n) / "images" / n) as im:
        H, W = im.height, im.width
    if H < T or W < T:
        continue
    x, y = int(rng.integers(0, W - T + 1)), int(rng.integers(0, H - T + 1))
    rows.append([f"T{k + 1:03d}", f"{region(n)}/images/{n}", x, y])
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["tile", "image", "x", "y"])
    w.writerows(rows)
print(len(rows), "tiles ->", out)
