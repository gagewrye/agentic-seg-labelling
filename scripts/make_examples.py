"""Example figures of the README from the licensed OpenEarthMap tiles in examples/openearthmap/tiles/.
usage: python scripts/make_examples.py [label pass=bT2]
Per tile: the image, the SAM patches, the agent labels of one pass, and the dataset's reference labels, with the
share of compared pixels where agent and reference agree (UNSURE patches and unlabelled reference pixels left out)."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]; D = ROOT / "examples" / "openearthmap" / "tiles"; OUT = ROOT / "docs" / "figures"
PASS = sys.argv[1] if len(sys.argv) > 1 else "bT2"
CODES = ["BARE", "RANGE", "DEV", "ROAD", "TREE", "WATER", "AGRI", "BUILD"]
COL = np.array([(0, 0, 0)] + [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in
               ("#b0703c", "#b8e07a", "#9a9a9a", "#4d4d4d", "#1f7a1f", "#2a6fdb", "#e6c23a", "#d62728")], np.uint8)
SRC = json.loads((ROOT / "examples" / "openearthmap" / "tiles.json").read_text())
NAME = {"bT2": "Opus, arm T guideline", "bv0": "Opus, first draft", "sboT2": "Sonnet, Opus arm T guideline", "hboT2": "Haiku, Opus arm T guideline"}
INK2 = "#666666"


def edges(pm):
    return (pm != np.roll(pm, 1, 0)) | (pm != np.roll(pm, 1, 1))


def panel_set(tiles, out):
    fig, axs = plt.subplots(len(tiles), 4, figsize=(10, 2.7 * len(tiles) + 0.6), gridspec_kw=dict(wspace=0.03, hspace=0.22))
    for r, t in enumerate(tiles):
        rgb = np.asarray(Image.open(D / f"{t}_image.png").convert("RGB")); pm = np.asarray(Image.open(D / f"{t}_patches.png")).astype(np.int64)
        ref = np.asarray(Image.open(D / f"{t}_reference.png")).astype(np.int64)
        lab = json.loads((D / f"{t}_labels_{PASS}.json").read_text())["labels"]; lut = np.zeros(pm.max() + 1, np.int64)
        for k, c in lab.items():
            if c in CODES:
                lut[int(k)] = CODES.index(c) + 1
        ag = lut[pm]; ok = (ag > 0) & (ref > 0); acc = float((ag[ok] == ref[ok]).mean())
        e = edges(pm); ov = rgb.copy(); ov[e] = (255, 255, 0)
        am = COL[ag].copy(); am[e] = (am[e] * 0.55).astype(np.uint8)
        for c, (img, title) in enumerate([(rgb, "image"), (ov, "SAM patches"), (am, f"agent labels ({NAME.get(PASS, PASS)})"), (COL[ref], "reference labels")]):
            ax = axs[r, c]; ax.imshow(img, interpolation="nearest"); ax.set_xticks([]); ax.set_yticks([])
            for s in ax.spines.values():
                s.set_visible(False)
            if r == 0:
                ax.set_title(title, fontsize=9)
        s = SRC[t]; axs[r, 0].set_ylabel(f"{s['region']}\n{s['licence']}", fontsize=8, color=INK2)
        axs[r, 1].set_xlabel(f"{pm.max()} patches", fontsize=8, color=INK2, labelpad=2)
        axs[r, 2].set_xlabel(f"same class as reference on {100 * acc:.0f}% of pixels", fontsize=8, color=INK2, labelpad=2)
    for i, c in enumerate(CODES):
        axs[-1, 0].plot([], [], "s", ms=9, color=COL[i + 1] / 255, mec="#999999", label=c)
    axs[-1, 0].plot([], [], "s", ms=9, color="black", label="unlabelled")
    fig.legend(*axs[-1, 0].get_legend_handles_labels(), loc="lower center", ncol=9, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 0.06))
    fig.savefig(out, dpi=110, bbox_inches="tight", facecolor="white"); plt.close(fig); print("wrote", out)


order = list(SRC)
panel_set(order[:4], OUT / "examples_1.png")
panel_set(order[4:], OUT / "examples_2.png")
