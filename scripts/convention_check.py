"""How much of each gain comes from one convention: bare ground in settlements is developed space (DEV), not bare land (BARE).
usage: python scripts/convention_check.py <tiles dir with patches and labels> <reference dir> <output dir>
Writes setB_dev_bare_error.csv (per label set) and setB_dev_bare_merged_gains.csv (gains with 8 classes, and with DEV and BARE scored as one)."""
import csv, json, sys
from pathlib import Path

import numpy as np

d, ref, out = map(Path, sys.argv[1:4]); C = "BARE RANGE DEV ROAD TREE WATER AGRI BUILD".split(); B, D = C.index("BARE"), C.index("DEV")
T = [e["tile"] for e in json.loads((d / "index.json").read_text())]; W = np.arange(len(T))[None]; I = np.random.default_rng(0).integers(0, len(T), (10000, len(T)))
PM = {t: np.load(d / f"{t}_patches.npy") for t in T}; G = {t: np.load(ref / f"{t}.npy").astype(int) - 1 for t in T}


def confusion(s):
    """per tile, pixels by [reference class, given class]"""
    m = np.zeros((len(T), 8, 8))
    for i, t in enumerate(T):
        code = np.full(PM[t].max() + 1, -1)
        for k, v in json.loads((d / f"{t}_labels_{s}.json").read_text())["labels"].items():
            if v in C:
                code[int(k)] = C.index(v)
        p, g = code[PM[t]], G[t]; ok = (g >= 0) & (g < 8) & (p >= 0)
        m[i] = np.bincount(g[ok] * 8 + p[ok], minlength=64).reshape(8, 8)
    return m


# label set: (labeller, whose evidence the editor read, editor, arm)
SETS = {"bv0n": ("Opus", "", "", "first draft"), "bD1n": ("Opus", "Opus", "Opus", "D"), "bS1n": ("Opus", "Opus", "Opus", "S"), "bT1n": ("Opus", "Opus", "Opus", "T"), "bohD1": ("Opus", "Opus", "Haiku", "D"),
        "bG1n": ("Opus", "Opus", "Opus", "D + gold"), "bv0x": ("Opus", "", "", "first draft, examples to labellers"),
        "sbv0n": ("Sonnet", "", "", "first draft"), "sbD1n": ("Sonnet", "Sonnet", "Sonnet", "D"), "sbS1n": ("Sonnet", "Sonnet", "Sonnet", "S"), "sbT1n": ("Sonnet", "Sonnet", "Sonnet", "T"), "sboD1n": ("Sonnet", "Sonnet", "Opus", "D"),
        "sbG1n": ("Sonnet", "Sonnet", "Sonnet", "D + gold"), "sboG1n": ("Sonnet", "Sonnet", "Opus", "D + gold"), "sbv0x": ("Sonnet", "", "", "first draft, examples to labellers"),
        "hbv0n": ("Haiku", "", "", "first draft"), "hbv0r": ("Haiku", "", "", "first draft"), "hbv0x": ("Haiku", "", "", "first draft, examples to labellers"), "hbv0xr": ("Haiku", "", "", "first draft, examples to labellers"),
        **{s: ("Haiku", "Haiku", "Haiku", a) for s, a in [("hbD1", "D"), ("hbD1r", "D"), *[(f"hbD1{e}", f"D, repeat {e}") for e in "bcde"], ("hbS1", "S"), ("hbS1r", "S"), ("hbT1", "T"), ("hbT1r", "T"), ("hbG1", "D + gold"), ("hbG1r", "D + gold")]},
        **{s: ("Haiku", "Haiku", "Opus", a) for s, a in [("hboD1", "D"), ("hboD1r", "D"), *[(f"hboD1{e}", f"D, repeat {e}") for e in "bcde"], ("hboS1", "S"), ("hboS1r", "S"), ("hboT1", "T"), ("hboT1r", "T"), ("hboG1", "D + gold"), ("hboG1r", "D + gold")]}}
M = {s: confusion(s) for s in SETS}


def right(m, merged):
    return np.einsum("tii->t", m) + (m[:, B, D] + m[:, D, B] if merged else 0)


rows = [["labels", "labeller", "evidence_from", "editor", "arm", "pixel_accuracy", "pixel_accuracy_dev_bare_merged", "dev_called_bare_pct_of_area", "bare_called_dev_pct_of_area"]]
for s, info in SETS.items():
    m = M[s]; n = m.sum(); rows.append([s, *info, round(right(m, 0).sum() / n, 4), round(right(m, 1).sum() / n, 4), round(100 * m[:, D, B].sum() / n, 2), round(100 * m[:, B, D].sum() / n, 2)])
csv.writer(open(out / "setB_dev_bare_error.csv", "w", newline="")).writerows(rows)

acc = lambda ss, idx, merged: np.mean([right(M[s], merged)[idx].sum(1) / M[s].sum((1, 2))[idx].sum(1) for s in ss], 0)
PAIRS = [("Opus, own editor + gold", ["bG1n"], ["bv0n"]), ("Opus, examples to labellers", ["bv0x"], ["bv0n"]), ("Opus, own editor, arm D", ["bD1n"], ["bv0n"]),
         ("Sonnet, own editor + gold", ["sbG1n"], ["sbv0n"]), ("Sonnet, Opus editor + gold", ["sboG1n"], ["sbv0n"]), ("Sonnet, examples to labellers", ["sbv0x"], ["sbv0n"]), ("Sonnet, own editor, arm D", ["sbD1n"], ["sbv0n"]),
         ("Haiku, own editor + gold", ["hbG1", "hbG1r"], ["hbv0n", "hbv0r"]), ("Haiku, Opus editor + gold", ["hboG1", "hboG1r"], ["hbv0n", "hbv0r"]), ("Haiku, examples to labellers", ["hbv0x", "hbv0xr"], ["hbv0n", "hbv0r"])]
rows = [["setup_minus_first_draft", "classes", "gain_points", "ci95_low", "ci95_high"]]
for name, a, b in PAIRS:
    for merged in (0, 1):
        v = 100 * (acc(a, I, merged) - acc(b, I, merged)); rows.append([name, "DEV and BARE merged" if merged else "8 classes", round(100 * float((acc(a, W, merged) - acc(b, W, merged))[0]), 2), *np.round(np.percentile(v, [2.5, 97.5]), 2)])
csv.writer(open(out / "setB_dev_bare_merged_gains.csv", "w", newline="")).writerows(rows)
