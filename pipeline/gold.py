"""Optional, gold: a few development tiles whose reference labels are shown to the guideline editor.

  python -m pipeline gold -c config.yaml <S1> <S2> [--n 8] [--mode random|confused] [--name gold]

random    n tiles at random: of 1000 seeded draws, the one whose rarest class has the largest share of the gold area.
          On the public test this did as well as the 'confused' choice; use it.
confused  the tiles that hold most of the mistakes the two labellers S1 and S2 make together (both gave the same code,
          the patch is at least 60% one other reference class), spread over the kinds of mistake. Needs the reference
          of every tile, not only of the gold tiles.
Writes <output>/tiles/<name>/ (refuses if it exists): tiles.txt, <tile>_truth.png (tile beside its reference, legend
underneath), gold_patches.csv (per patch: area, majority reference code, its share, the two labellers' codes) and
gold_confusion_<S>.csv (reference rows against labeller columns, shares of area). Show the editor this folder with
prompts/EDITOR_TASK_GOLD.md."""
import collections
import csv
import json
import random

import numpy as np
from PIL import Image

from .common import tiles


def run(cfg, args):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    d = cfg.tiles_dir; S = [args.s1, args.s2]; n = args.n; out = d / (args.name or "gold")
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")
    rc = [c for c in cfg["codes"] if c.get("reference_value") is not None]; CODES = [c["code"] for c in rc]; K = len(CODES)
    lut = np.zeros(256, np.int64); lut[[c["reference_value"] for c in rc]] = np.arange(1, K + 1)
    COL = ["#000000"] + [c.get("colour", "#888888") for c in rc]
    names = tiles(d); share, patches, mist = {}, {}, {}
    for t in names:
        g = lut[np.load(cfg.ref_dir / f"{t}.npy").astype(np.int64)]; pm = np.load(d / f"{t}_patches.npy").astype(np.int64)
        share[t] = np.bincount(g.ravel(), minlength=K + 1)[1:] / g.size
        cnt = np.bincount(pm.ravel() * (K + 1) + g.ravel(), minlength=(int(pm.max()) + 1) * (K + 1)).reshape(-1, K + 1)[:, 1:]
        lab = [json.loads((d / f"{t}_labels_{s}.json").read_text())["labels"] for s in S]; patches[t] = []; mist[t] = collections.Counter()
        for p in json.loads((d / f"{t}.json").read_text())["patches"]:
            bc = cnt[p["id"]]
            if not bc.sum():
                continue
            k = int(bc.argmax()); pur = bc[k] / bc.sum(); cs = [l.get(str(p["id"]), "MISSING") for l in lab]
            patches[t].append((p["id"], bc, k, pur, cs))
            if cs[0] == cs[1] and cs[0] in CODES and cs[0] != CODES[k] and pur >= 0.6:
                mist[t][(CODES[k], cs[0])] += int(bc.sum())
    pool = sum(mist.values(), collections.Counter()); tot = sum(pool.values()) or 1
    held = lambda pk: {c: sum(mist[t][c] for t in pk) / pool[c] for c in pool}
    value = lambda pk: sum(pool[c] / tot * np.sqrt(h) for c, h in held(pk).items())
    draw = lambda seed: random.Random(seed).sample(names, n)

    def rarest(pk):
        c = sum(share[t] for t in pk); return float((c / c.sum()).min())
    if args.mode == "confused":
        picked = []
        for _ in range(n):
            picked.append(max((t for t in names if t not in picked), key=lambda t: (value(picked + [t]), t)))
    else:
        picked = draw(max(range(1000), key=lambda sd: (rarest(draw(sd)), -sd)))
    print(args.mode, sorted(picked), f"holds {sum(mist[t][c] for t in picked for c in pool) / tot:.0%} of the joint-mistake area")
    out.mkdir(); (out / "tiles.txt").write_text("\n".join(sorted(picked)))
    conf = {s: np.zeros((K, K + 1)) for s in S}; rows = []
    for t in sorted(picked):
        g = lut[np.load(cfg.ref_dir / f"{t}.npy").astype(np.int64)]; rgb = np.asarray(Image.open(d / f"{t}_rgb.png").convert("RGB"))
        fig, ax = plt.subplots(1, 2, figsize=(12, 6.4)); ax[0].imshow(rgb); ax[0].set_title(t)
        ax[1].imshow(g, cmap=ListedColormap(COL), vmin=0, vmax=K, interpolation="nearest"); ax[1].set_title("reference: " + "  ".join(CODES), fontsize=9)
        for i, c in enumerate(CODES):
            ax[1].plot([], [], "s", color=COL[i + 1], markeredgecolor="k", label=c)
        ax[1].legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=min(K, 8), fontsize=8, frameon=False)
        for a in ax:
            a.axis("off")
        fig.tight_layout(); fig.savefig(out / f"{t}_truth.png", dpi=110); plt.close(fig)
        for pid, bc, k, pur, cs in patches[t]:
            rows.append([t, pid, int(bc.sum()), CODES[k], round(pur, 2)] + cs)
            for s, c in zip(S, cs):
                conf[s][:, CODES.index(c) if c in CODES else K] += bc
    with open(out / "gold_patches.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["tile", "patch", "area_px", "true_code", "share_true"] + [f"labeller_{s}" for s in S]); w.writerows(rows)
    for s in S:
        with open(out / f"gold_confusion_{s}.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["true \\ labelled"] + CODES + ["OTHER", "share_of_area", "labelled_right"])
            for i, c in enumerate(CODES):
                r = conf[s][i]; w.writerow([c] + [round(v / max(r.sum(), 1), 3) for v in r] + [round(r.sum() / conf[s].sum(), 3), round(r[i] / max(r.sum(), 1), 3)])
    print("wrote", out)
