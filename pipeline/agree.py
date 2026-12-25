"""Step 6, agree: agreement between two label passes over the same tiles, and the disagreement table for the editor.

  python -m pipeline agree -c config.yaml <suffix 1> <suffix 2>

Uses no reference labels. Writes into <output>/tiles/:
  agree_<S1>_<S2>.csv         ALL and per code: patches given that code by either pass, share with the same code by
                              patch and by area (pixels); then the 15 most frequent disagreeing code pairs with their
                              share of the area. This file is what the guideline editor reads (arm T: nothing else).
  agree_<S1>_<S2>_parent.csv  the same on the parent classes of the config.
A patch the second pass left out counts as code MISSING. Same format as the public test's tables, so results/ can be
regenerated. Refuses to overwrite."""
import collections
import json

from .common import labels, tiles, write_csv


def table(d, names, a, b, f):
    per = collections.defaultdict(lambda: [0, 0, 0.0, 0.0]); pairs = collections.Counter(); parea = collections.Counter()
    for t in names:
        A, B = labels(d, t, a), labels(d, t, b); area = {str(p["id"]): p["area_px"] for p in json.loads((d / f"{t}.json").read_text())["patches"]}
        for k in A:
            if k not in area:                      # an override of an auto patch: not part of the labelled set
                continue
            ca, cb = f(A[k]), f(B.get(k, "MISSING"))
            for c in {ca, cb}:
                per[c][0] += 1; per[c][1] += ca == cb; per[c][2] += area[k]; per[c][3] += area[k] * (ca == cb)
            per["ALL"][0] += 1; per["ALL"][1] += ca == cb; per["ALL"][2] += area[k]; per["ALL"][3] += area[k] * (ca == cb)
            if ca != cb:
                q = "/".join(sorted((ca, cb))); pairs[q] += 1; parea[q] += area[k]
    rows = [["code", "patches", "same_by_patch", "same_by_area"]]
    for c in ["ALL"] + sorted(k for k in per if k != "ALL"):
        rows.append([c, per[c][0], round(per[c][1] / per[c][0], 3), round(per[c][3] / max(per[c][2], 1), 3)])
    rows += [[], ["pair", "patches", "share_of_area"]]
    rows += [[q, n, round(parea[q] / per["ALL"][2], 4)] for q, n in pairs.most_common(15)]
    return rows


def run(cfg, args):
    d = cfg.tiles_dir; a, b = args.s1, args.s2
    names = [t for t in tiles(d) if (d / f"{t}_labels_{a}.json").exists()]
    write_csv(d / f"agree_{a}_{b}.csv", table(d, names, a, b, lambda c: c), args.overwrite)
    par = lambda c: str(cfg.parent_of.get(c) or c)
    write_csv(d / f"agree_{a}_{b}_parent.csv", table(d, names, a, b, par), args.overwrite)
