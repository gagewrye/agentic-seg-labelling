"""Step 7, finalize: one final label per patch, from the auto pre-labels, a labelling pass and an optional review pass.

  python -m pipeline finalize -c config.yaml <suffix> [--review R]

Per patch: the labeller's code; an auto pre-label where the labeller gave none (a labeller may override an auto patch);
UNSURE for a patch nobody labelled; and, where the result is an unsure code (unsure_codes, default UNSURE and MIX) and
a review pass R exists, the reviewer's code. Writes <tile>_labels.json per tile and <tiles>/final.csv (per tile: patches, auto, auto overridden,
to label, not labelled, left in an ignore or unsure code)."""
import json

from .common import tiles, write_csv


def run(cfg, args):
    d = cfg.tiles_dir; s = args.suffix; rows = [["tile", "patches", "auto", "auto_overridden_by_labeller", "to_label", "not_labelled", "left_ignore_or_unsure"]]
    unsure = "UNSURE" if "UNSURE" in cfg.codes else sorted(cfg.unsure)[0]
    for t in tiles(d):
        m = json.loads((d / f"{t}.json").read_text()); p = d / f"{t}_labels_{s}.json"
        A = json.loads(p.read_text())["labels"] if p.exists() else {}
        rp = d / f"{t}_labels_{args.review}.json" if args.review else None
        R = json.loads(rp.read_text())["labels"] if rp is not None and rp.exists() else {}
        fin = dict(m.get("auto", {})); over = sum(k in A and A[k] != v for k, v in fin.items()); miss = 0
        for q in m["patches"]:
            if str(q["id"]) not in A:
                miss += 1; fin[str(q["id"])] = unsure
        fin.update(A)
        for k, v in R.items():
            if fin.get(k) in cfg.unsure:
                fin[k] = v
        (d / f"{t}_labels.json").write_text(json.dumps(dict(tile=t, labels=fin, source=dict(labels=s, review=args.review, guideline=args.guideline))))
        rows.append([t, len(fin), len(m.get("auto", {})), over, len(m["patches"]), miss, sum(v in cfg.ignore for v in fin.values())])
    tot = ["all"] + [sum(r[i] for r in rows[1:]) for i in range(1, 7)]
    write_csv(d / "final.csv", rows + [tot], overwrite=True)
