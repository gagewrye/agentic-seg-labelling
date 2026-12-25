"""Which held-out tiles were cut from the same source image as a development tile, and how much they overlap.

usage: python overlap.py dev_tiles.csv heldout_tiles.csv <out list of held-out tiles with no shared image>

The two sets were drawn independently from the same validation images (seeds 0 and 1), so some held-out tiles come from
an image that also gave a development tile, and their crops can overlap. The list written here is used for a
sensitivity check: `python -m pipeline score ... --tiles-file <list>`."""
import csv
import sys

dev = {r["image"]: r for r in csv.DictReader(open(sys.argv[1]))}
keep = []
for r in csv.DictReader(open(sys.argv[2])):
    d = dev.get(r["image"])
    if d is None:
        keep.append(r["tile"]); continue
    dx = max(0, 512 - abs(int(d["x"]) - int(r["x"]))); dy = max(0, 512 - abs(int(d["y"]) - int(r["y"])))
    print(f"held-out {r['tile']} shares {r['image']} with development {d['tile']}: {dx * dy / 512 ** 2:.0%} of the tile overlaps")
open(sys.argv[3], "w").write("\n".join(keep) + "\n")
print(len(keep), "held-out tiles share no image with the development set ->", sys.argv[3])
