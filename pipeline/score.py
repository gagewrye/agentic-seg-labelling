"""Step 9, score: label passes against a reference raster, when one exists. Run only after all labelling is finished.

  python -m pipeline score -c config.yaml <S> [<S> ...] [--name NAME] [--tiles-file list.txt] [--reference DIR]
  python -m pipeline residual -c config.yaml <S> [<S> ...] [--name NAME]

score     per label set: pixel accuracy, IoU per class, mean IoU, pixels compared; first the patch ceiling (every
          patch given its majority reference class, the best any labeller can do with these patches). An argument
          S1+S2 scores S1 separately on the patches where S1 and S2 agree and where they differ.
residual  share of labelled area in patches whose code is not the patch's majority reference class, split into clear
          patches (at least 60% one reference class) and mixed ones, and the 8 largest (reference -> given) groups.
Classes are the codes with a reference_value in the config, in config order. Reference pixels with any other value,
and pixels whose patch got an ignore or unsure code, are left out. Writes <output>/scores/score_<NAME>.csv or
residual_<NAME>.csv (NAME defaults to the suffixes joined by _). Refuses to overwrite."""
import collections
import json
from pathlib import Path

import numpy as np

from .common import labels, tiles, write_csv


def setup(cfg, args):
    d = cfg.tiles_dir; ref = Path(args.reference) if args.reference else cfg.ref_dir
    names = Path(args.tiles_file).read_text().split() if args.tiles_file else tiles(d)
    codes = [c["code"] for c in cfg["codes"] if c.get("reference_value") is not None]
    vals = [c["reference_value"] for c in cfg["codes"] if c.get("reference_value") is not None]
    lut = np.full(max(256, max(vals) + 1), -1, np.int64); lut[vals] = np.arange(len(vals))
    out = cfg.out / "scores"; out.mkdir(parents=True, exist_ok=True)
    name = args.name or "_".join(s.replace("+", "-") for s in args.suffixes)
    return d, ref, names, codes, lut, out, name


def run(cfg, args):
    d, ref, names, codes, lut, out, name = setup(cfg, args); K = len(codes); rows = []
    gt = lambda t: lut[np.load(ref / f"{t}.npy").astype(np.int64)]

    def score(label, pred_of):
        cm = np.zeros((K, K), np.int64)
        for t in names:
            g = gt(t); p = pred_of(t); ok = (g >= 0) & (p >= 0); np.add.at(cm, (g[ok], p[ok]), 1)
        iou = [cm[i, i] / max(cm[i].sum() + cm[:, i].sum() - cm[i, i], 1) for i in range(K)]
        rows.append([label, round(np.trace(cm) / cm.sum(), 4), round(float(np.mean(iou)), 4)] + [round(v, 3) for v in iou] + [int(cm.sum())])

    def painted(t, lab):
        pm = np.load(d / f"{t}_patches.npy"); lt = np.full(int(pm.max()) + 1, -1)
        for k, c in lab.items():
            if c in codes and int(k) < len(lt):
                lt[int(k)] = codes.index(c)
        return lt[pm]

    def ceiling(t):
        pm = np.load(d / f"{t}_patches.npy"); g = gt(t); o = np.full(pm.shape, -1)
        for v in np.unique(pm[pm > 0]):
            m = pm == v; gv = g[m]; gv = gv[gv >= 0]
            if gv.size:
                o[m] = np.bincount(gv, minlength=K).argmax()
        return o

    def full(t, s):                                # labeller codes over the auto pre-labels
        return {**json.loads((d / f"{t}.json").read_text()).get("auto", {}), **labels(d, t, s)}

    score("patch ceiling (majority true class per patch)", ceiling)
    for s in args.suffixes:
        if "+" not in s:
            score(s, lambda t, s=s: painted(t, full(t, s))); continue
        a, b = s.split("+")
        for nm, keep in ((f"{a} where {a} and {b} agree", True), (f"{a} where they differ", False)):
            score(nm, lambda t, keep=keep: painted(t, {k: c for k, c in full(t, a).items() if (full(t, b).get(k) == c) == keep}))
    write_csv(out / f"score_{name}.csv", [["labels", "pixel_accuracy", "mean_iou"] + [f"iou_{c}" for c in codes] + ["pixels"]] + rows, args.overwrite)


def residual(cfg, args):
    d, ref, names, codes, lut, out, name = setup(cfg, args); K = len(codes); rows = []
    for s in args.suffixes:
        tot = clear = mixed = 0; grp = collections.Counter()
        for t in names:
            g = lut[np.load(ref / f"{t}.npy").astype(np.int64)] + 1; pm = np.load(d / f"{t}_patches.npy").astype(np.int64)
            cnt = np.bincount(pm.ravel() * (K + 1) + g.ravel(), minlength=(int(pm.max()) + 1) * (K + 1)).reshape(-1, K + 1)[:, 1:]
            for k, c in labels(d, t, s).items():
                bc = cnt[int(k)]; a = int(bc.sum())
                if not a:
                    continue
                tot += a; m = int(bc.argmax())
                if c == codes[m]:
                    continue
                if bc[m] / a >= 0.6: clear += a; grp[(codes[m], c)] += a
                else: mixed += a
        rows += [[s, "wrong call, all patches", round((clear + mixed) / tot, 4)], [s, "wrong call, clear patches", round(clear / tot, 4)],
                 [s, "wrong call, mixed patches", round(mixed / tot, 4)]]
        rows += [[s, f"{a} -> {b}", round(v / tot, 4)] for (a, b), v in grp.most_common(8)]
    write_csv(out / f"residual_{name}.csv", [["labels", "what", "share_of_labelled_area"]] + rows, args.overwrite)
