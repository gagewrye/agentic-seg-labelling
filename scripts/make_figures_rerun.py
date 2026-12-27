"""Chart of the repeated edits (docs/figures/editor_repeats.png), from the tables in results/. usage: python scripts/make_figures_rerun.py"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(__file__).resolve().parents[1]; S = R / "results/public_test/scores"; OUT = R / "docs/figures"
MODEL = {"Opus": "#257de0", "Sonnet": "#f47230", "Haiku": "#00b894"}
INK, INK2, GRID, GREY = "#191919", "#666666", "#e6e6e6", "#b5b5b5"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GREY, "axes.labelcolor": INK2, "text.color": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})
B = {}
for f in ("fill_in", "haiku_repeat", "haiku_gold_opus_editor", "repeat_edits_fewshot"):
    for x in list(csv.reader(open(S / f"setB_gt_scores_{f}.csv")))[1:]:
        B[x[0]] = (float(x[1]), float(x[2]))


def save(fig, name):
    fig.savefig(OUT / name, bbox_inches="tight", facecolor="white"); plt.close(fig); print("wrote", OUT / name)


E = "bcde"
# ---- Haiku labelling: repeated edits from the same evidence, and three ways of using the gold set
O = {}
for x in list(csv.reader(open(S / "setB_gt_scores_haiku.csv")))[1:]:
    O[x[0]] = float(x[1])
a = lambda s: B[s][0]
RR = [("First draft, no edit", [], [a("hbv0n"), a("hbv0r")]),
      ("Haiku editor", [a("hbD1" + e) for e in E], [O["hbD1"], a("hbD1r")]),
      ("Opus editor", [a("hboD1" + e) for e in E], [O["hboD1"], a("hboD1r")]),
      ("Haiku editor, shown the gold examples", [], [a("hbG1"), a("hbG1r")]),
      ("Opus editor, shown the gold examples", [], [a("hboG1"), a("hboG1r")]),
      ("First draft, labellers shown the gold examples", [], [a("hbv0x"), a("hbv0xr")]),
      ("Original Opus edit, labellers shown the gold examples", [], [a("hboD1x"), a("hboD1xr")])]
fig, ax = plt.subplots(figsize=(8.2, 3.9)); H = MODEL["Haiku"]
for i, (_, new, two) in enumerate(RR):
    y = len(RR) - 1 - i; ax.axhline(y, color=GRID, lw=0.6, zorder=0)
    ax.plot(two, [y, y], color=H, lw=2, zorder=3); ax.plot(two, [y, y], "o", ms=8, color=H, mec="white", mew=1.3, zorder=4)
    ax.plot(new, [y] * len(new), "D", ms=7, mfc="white", mec=H, mew=1.8, zorder=5)
ax.set_yticks(range(len(RR))); ax.set_yticklabels([r[0] for r in RR][::-1]); ax.set_xlim(0.60, 0.72); ax.xaxis.grid(True, color=GRID, zorder=0)
ax.set_axisbelow(True); ax.tick_params(length=0); ax.spines["left"].set_visible(False); ax.set_xlabel("Pixel accuracy, 48 held-out tiles")
ax.plot([], [], "o-", ms=8, lw=2, color=H, mec="white", label="one guideline, two passes"); ax.plot([], [], "D", ms=7, mfc="white", mec=H, mew=1.8, label="fresh edit of the same evidence, one pass each")
ax.legend(frameon=False, ncol=2, loc="upper left", bbox_to_anchor=(-0.55, -0.16), fontsize=9)
ax.set_title("Haiku labelling: the original Opus edit was not typical", loc="left", fontsize=11, fontweight="bold")
save(fig, "editor_repeats.png")
