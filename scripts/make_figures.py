"""Charts of docs/figures/ from the tables in results/. usage: python scripts/make_figures.py
Every number drawn here is read from a csv in results/; nothing is typed in by hand except the dataset authors' 78%
two-annotator figure (a reference line, from the OpenEarthMap paper)."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

R = Path(__file__).resolve().parents[1] / "results"; OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"; OUT.mkdir(parents=True, exist_ok=True)
MODEL = {"Opus": "#257de0", "Sonnet": "#f47230", "Haiku": "#00b894"}
INK, INK2, GRID, GREY = "#191919", "#666666", "#e6e6e6", "#b5b5b5"
HUMAN = 0.78                       # OpenEarthMap paper: same class on 78% of pixels when two people labelled 200 images
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GREY, "axes.labelcolor": INK2, "text.color": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})


def rows(p):
    return list(csv.reader(open(R / p)))


def scores(*files):
    """label set -> (pixel accuracy, mean IoU, {class: IoU}) from score csvs"""
    out = {}
    for f in files:
        r = rows(f"public_test/scores/{f}"); h = r[0]
        for x in r[1:]:
            out[x[0]] = (float(x[1]), float(x[2]), {h[i][4:]: float(x[i]) for i in range(3, 11)})
    return out


def agree_all(p):
    r = rows(p); return float(r[1][2]), float(r[1][3])


def save(fig, name):
    fig.savefig(OUT / name, bbox_inches="tight", facecolor="white"); plt.close(fig); print("wrote", OUT / name)


B = scores("setB_gt_scores_opus.csv", "setB_gt_scores_sonnet.csv", "setB_gt_scores_haiku.csv", "setB_gt_scores_sonnet_gold_confused.csv")
A = scores("setA_gt_scores_opus.csv", "setA_gt_scores_sonnet.csv", "setA_gt_scores_haiku.csv")
CEIL_B = B["patch ceiling (majority true class per patch)"]

# ---- 1. held-out accuracy and mean IoU by guideline and labeller model
ROWS = [("First draft (published class definitions)", [("Opus", ["bv0"]), ("Sonnet", ["sbv0"]), ("Haiku", ["hbv0"])]),
        ("Arm D: editor read both labellers' notes + table", [("Opus", ["bD2"]), ("Sonnet", ["sbD1"]), ("Haiku", ["hbD1"])]),
        ("Arm S: editor read one labeller's notes", [("Opus", ["bS2"]), ("Sonnet", ["sbS1"])]),
        ("Arm T: editor read the disagreement table only", [("Opus", ["bT2"]), ("Sonnet", ["sbT1"])]),
        ("Opus arm T guideline, other labellers", [("Sonnet", ["sboT2"]), ("Haiku", ["hboT2"])]),
        ("Arm D, Haiku notes and table, Opus editor", [("Haiku", ["hboD1"])]),
        ("Arm D + random gold set (2 passes)", [("Sonnet", ["sbG1a", "sbG1b"])]),
        ("Arm D + mistake-driven gold set (2 passes)", [("Sonnet", ["sbC1a", "sbC1b"])])]
fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.6), sharey=True, gridspec_kw=dict(wspace=0.08))
for j, (ax, title, lim, ref) in enumerate(zip(axs, ["Pixel accuracy", "Mean IoU (8 classes)"], [(0.60, 0.86), (0.44, 0.76)],
                                              [(HUMAN, "two people\nagree 0.78"), None])):
    for i, (lab, pts) in enumerate(ROWS):
        y = len(ROWS) - 1 - i
        for m, ss in pts:
            for s in ss:
                ax.plot(B[s][j], y, "o", ms=8, color=MODEL[m], mec="white", mew=1.5, zorder=4)
    c = CEIL_B[j]; ax.axvline(c, color=INK2, lw=1.2, ls=(0, (6, 4)), zorder=2)
    ax.text(c, len(ROWS) - 0.45, f"patch ceiling\n{c:.3f}", ha="center", va="bottom", fontsize=8, color=INK2)
    if ref:
        ax.axvline(ref[0], color=INK2, lw=1.2, ls=(0, (1, 2)), zorder=2); ax.text(ref[0], len(ROWS) - 0.45, ref[1], ha="center", va="bottom", fontsize=8, color=INK2)
    ax.set_xlim(*lim); ax.xaxis.grid(True, color=GRID, zorder=0); ax.set_axisbelow(True); ax.tick_params(length=0)
    ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", pad=34)
    for y in range(len(ROWS)):
        ax.axhline(y, color=GRID, lw=0.6, zorder=0)
axs[0].set_yticks(range(len(ROWS))); axs[0].set_yticklabels([r[0] for r in ROWS][::-1]); axs[0].spines["left"].set_visible(False); axs[1].spines["left"].set_visible(False)
for m, c in MODEL.items():
    axs[0].plot([], [], "o", ms=8, color=c, mec="white", label=f"{m} labelling")
axs[0].legend(frameon=False, ncol=3, loc="upper left", bbox_to_anchor=(-0.9, -0.08), fontsize=9)
fig.suptitle("Held-out tiles (48, never used to revise a guideline): one labelling pass per point", x=0.01, ha="left", y=1.12, fontsize=11.5, fontweight="bold")
save(fig, "heldout_scores.png")

# ---- 2. development tiles: agreement of two blind labellers against their accuracy
PAIRS = [("Opus", "r0a", "r0b", "draft"), ("Opus", "r1Da", "r1Db", "D1"), ("Opus", "r1Sa", "r1Sb", "S1"), ("Opus", "r1Ta", "r1Tb", "T1"),
         ("Opus", "r2Da", "r2Db", "D2"), ("Opus", "r2Sa", "r2Sb", "S2"), ("Opus", "r2Ta", "r2Tb", "T2"),
         ("Sonnet", "s0a", "s0b", "draft"), ("Sonnet", "s1Da", "s1Db", "D1"), ("Sonnet", "s1Sa", "s1Sb", "S1"), ("Sonnet", "s1Ta", "s1Tb", "T1"),
         ("Haiku", "h0a", "h0b", "draft"), ("Haiku", "h1Da", "h1Db", "D1, Haiku editor"), ("Haiku", "h1oDa", "h1oDb", "D1, Opus editor")]
OFF = {("Opus", "S1"): (-6, -15), ("Opus", "D2"): (6, -12), ("Opus", "T1"): (-16, 6), ("Opus", "T2"): (-6, 7), ("Opus", "S2"): (6, -4), ("Opus", "D1"): (6, 2),
       ("Opus", "draft"): (-10, -15), ("Sonnet", "T1"): (7, -3), ("Sonnet", "S1"): (6, -4), ("Sonnet", "D1"): (-22, 4), ("Haiku", "D1, Haiku editor"): (6, -9)}
fig, ax = plt.subplots(figsize=(7.4, 4.6))
for m, a, b, lab in PAIRS:
    ag = agree_all(f"public_test/agreement_dev/agree_{a}_{b}.csv")[0]; acc = (A[a][0] + A[b][0]) / 2
    ax.plot(ag, acc, "o", ms=8, color=MODEL[m], mec="white", mew=1.5, zorder=4)
    ax.annotate(lab, (ag, acc), xytext=OFF.get((m, lab), (6, -3)), textcoords="offset points", fontsize=8, color=INK2)
for m, c in MODEL.items():
    ax.plot([], [], "o", ms=8, color=c, mec="white", label=m)
ax.legend(frameon=False, loc="upper left", fontsize=9)
ax.set_xlabel("Two blind labellers give the same code (share of patches)"); ax.set_ylabel("Pixel accuracy (mean of the two passes)")
ax.grid(True, color=GRID, zorder=0); ax.set_axisbelow(True); ax.tick_params(length=0); ax.set_xlim(0.81, 0.93); ax.set_ylim(0.60, 0.74)
ax.set_title("Development tiles (47): agreement and accuracy per guideline", loc="left", fontsize=11, fontweight="bold")
save(fig, "dev_agreement_vs_accuracy.png")

# ---- 3. accuracy where two blind labellers agree and where they differ (first draft, development tiles)
fig, ax = plt.subplots(figsize=(6.8, 3.4)); w = 0.24
for k, (m, a, b) in enumerate([("Opus", "r0a", "r0b"), ("Sonnet", "s0a", "s0b"), ("Haiku", "h0a", "h0b")]):
    vals = [A[f"{a} where {a} and {b} agree"][0], A[f"{a} where they differ"][0]]
    for i, v in enumerate(vals):
        x = i + (k - 1) * (w + 0.03); ax.bar(x, v, w, color=MODEL[m], label=m if i == 0 else None, zorder=3)
        ax.text(x, v + 0.012, f"{v:.2f}", ha="center", va="bottom", fontsize=8.5)
ax.set_xticks([0, 1]); ax.set_xticklabels(["patches where the two agree", "patches where they differ"]); ax.set_ylim(0, 0.85)
ax.set_ylabel("Pixel accuracy"); ax.yaxis.grid(True, color=GRID, zorder=0); ax.set_axisbelow(True); ax.tick_params(length=0)
ax.legend(frameon=False, ncol=3, loc="upper right", fontsize=9)
ax.set_title("Disagreement flags errors (first-draft guideline, development tiles)", loc="left", fontsize=11, fontweight="bold")
save(fig, "agree_vs_differ.png")

# ---- 4. cost per labelling pass and accuracy against cost per tile (held-out)
cost = {x[0]: (x[1], float(x[7])) for x in rows("public_test/cost/cost_usd.csv")[1:]}
name = lambda mdl: next(k for k in MODEL if k.lower() in mdl)
fig, ax = plt.subplots(figsize=(6.6, 2.2))
for i, m in enumerate(MODEL):
    v = [u for k, (mdl, u) in cost.items() if not k.startswith("edit") and name(mdl) == m]
    y = 2 - i; ax.plot([min(v), max(v)], [y, y], color=MODEL[m], lw=8, solid_capstyle="butt", zorder=3)
    ax.text(max(v) + 0.25, y, f"\\${min(v):.2f} to \\${max(v):.2f} a pass ({len(v)} passes)", va="center", fontsize=8.5)
ax.set_yticks([2, 1, 0]); ax.set_yticklabels(list(MODEL)); ax.set_xlim(0, 20); ax.set_xlabel("US dollars per labelling pass over 47-48 tiles (API list price)")
ax.xaxis.grid(True, color=GRID, zorder=0); ax.set_axisbelow(True); ax.tick_params(length=0); ax.spines["left"].set_visible(False)
ax.set_title("Cost of one labelling pass, every pass of the public test", loc="left", fontsize=11, fontweight="bold")
save(fig, "cost_per_pass.png")

PTS = [("Opus", "bv0", "first draft"), ("Opus", "bT2", "own arm T guideline"), ("Sonnet", "sbv0", "first draft"), ("Sonnet", "sbD1", "own arm D guideline"),
       ("Sonnet", "sboT2", "Opus arm T guideline"), ("Sonnet", "sbG1b", "arm D + gold set"), ("Haiku", "hbv0", "first draft"),
       ("Haiku", "hbD1", "Haiku-edited guideline"), ("Haiku", "hboD1", "Opus-edited guideline"), ("Haiku", "hboT2", "Opus arm T guideline")]
OFF = {"bv0": (7, -10), "sbv0": (7, -10), "sbD1": (7, 3), "sboT2": (-104, 4), "sbG1b": (-84, 2), "hbD1": (7, 2), "hboD1": (7, -8), "hboT2": (7, 3), "bT2": (7, 3), "hbv0": (7, -11)}
fig, ax = plt.subplots(figsize=(7.4, 4.4))
for m, s, lab in PTS:
    x = cost[s][1] / 48; y = B[s][0]
    ax.plot(x, y, "o", ms=8, color=MODEL[m], mec="white", mew=1.5, zorder=4)
    ax.annotate(lab, (x, y), xytext=OFF.get(s, (7, -3)), textcoords="offset points", fontsize=8, color=INK2)
ax.axhline(HUMAN, color=INK2, lw=1.2, ls=(0, (1, 2))); ax.text(0.0205, HUMAN + 0.002, "two people, 0.78", fontsize=8, color=INK2, va="bottom")
ax.set_xscale("log"); ax.set_xlim(0.02, 0.4); ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator()); ax.set_xticks([0.025, 0.05, 0.1, 0.2, 0.4]); ax.set_xticklabels(["\\$0.025", "\\$0.05", "\\$0.10", "\\$0.20", "\\$0.40"])
ax.set_ylim(0.62, 0.79); ax.grid(True, color=GRID, zorder=0); ax.set_axisbelow(True); ax.tick_params(length=0)
for m, c in MODEL.items():
    ax.plot([], [], "o", ms=8, color=c, mec="white", label=f"{m} labelling")
ax.legend(frameon=False, loc="lower right", fontsize=9)
ax.set_xlabel("Labelling cost per tile (API list price, log scale)"); ax.set_ylabel("Pixel accuracy, held-out tiles")
ax.set_title("Accuracy against labelling cost (one pass per point)", loc="left", fontsize=11, fontweight="bold")
save(fig, "accuracy_vs_cost.png")

# ---- 5. per-class IoU on held-out tiles, Opus first draft against the Opus arm T guideline
CL = ["BARE", "RANGE", "DEV", "ROAD", "TREE", "WATER", "AGRI", "BUILD"]
fig, ax = plt.subplots(figsize=(7.6, 3.4)); w = 0.36
for k, (s, lab, col) in enumerate([("bv0", "first draft", "#a9cdf3"), ("bT2", "arm T guideline", MODEL["Opus"])]):
    for i, c in enumerate(CL):
        v = B[s][2][c]; x = i + (k - 0.5) * (w + 0.03); ax.bar(x, v, w, color=col, label=lab if i == 0 else None, zorder=3)
        ax.text(x, v + 0.015, f"{v:.2f}", ha="center", va="bottom", fontsize=7.5)
ax.set_xticks(range(len(CL))); ax.set_xticklabels(CL); ax.set_ylim(0, 1); ax.set_ylabel("IoU")
ax.yaxis.grid(True, color=GRID, zorder=0); ax.set_axisbelow(True); ax.tick_params(length=0); ax.legend(frameon=False, ncol=2, loc="upper left", fontsize=9)
ax.set_title("Opus labelling, held-out tiles: IoU per class before and after revision", loc="left", fontsize=11, fontweight="bold")
save(fig, "class_iou_opus.png")

# ---- 6. what is still wrong after each Sonnet guideline (share of labelled area, clear patches)
res = rows("public_test/scores/setB_residual_sonnet.csv")[1:]
G = [("sbv0", "first draft"), ("sbD1", "arm D"), ("sbG1a", "D + random gold"), ("sbC1a", "D + mistake gold")]
GR = ["DEV -> BARE", "DEV -> ROAD", "AGRI -> RANGE", "RANGE -> AGRI", "RANGE -> TREE", "RANGE -> DEV", "BUILD -> DEV"]
val = {(x[0], x[1]): float(x[2]) for x in res}
mat = [[val.get((s, g)) for s, _ in G] for g in GR]
tot = [val[(s, "wrong call, clear patches")] for s, _ in G]
fig, ax = plt.subplots(figsize=(7.2, 3.9))
import numpy as np
M = np.array([[v if v is not None else np.nan for v in r] for r in mat])
ax.imshow(np.nan_to_num(M, nan=0), cmap=matplotlib.colors.LinearSegmentedColormap.from_list("o", ["#ffffff", "#f47230"]), vmin=0, vmax=0.06, aspect="auto")
for i in range(len(GR)):
    for j in range(len(G)):
        v = M[i, j]; ax.text(j, i, "under 0.5%" if np.isnan(v) else f"{100 * v:.1f}%", ha="center", va="center", fontsize=8.5, color=INK if not np.isnan(v) else INK2)
ax.set_xticks(range(len(G))); ax.set_xticklabels([f"{g}\n(all clear: {100 * t:.1f}%)" for (_, g), t in zip(G, tot)], fontsize=8.5)
ax.set_yticks(range(len(GR))); ax.set_yticklabels([f"{g.split(' -> ')[0]} given {g.split(' -> ')[1]}" for g in GR]); ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_title("Sonnet, held-out tiles: area in clear patches given the wrong code", loc="left", fontsize=11, fontweight="bold")
fig.text(0.01, -0.06, "Share of labelled area. Clear patch: at least 60% one reference class. Blank groups were not among the 8 largest for that guideline.", fontsize=7.5, color=INK2)
save(fig, "residual_sonnet.png")

# ---- 7. private case study: per-code agreement of two blind labellers, guideline 4.2 on unused tiles
r = rows("case_study/code_agreement_v42.csv"); k = r.index([]); cc = r[1:k]
labs = [f"{x[0]} ({(int(x[1]) + int(x[2])) // 2})" for x in cc]; vals = [float(x[3]) for x in cc]
fig, ax = plt.subplots(figsize=(6.8, 4.0)); ys = list(range(len(labs)))[::-1]
ax.barh(ys, vals, 0.6, color=MODEL["Opus"], zorder=3)
for y, v in zip(ys, vals):
    ax.text(v + 0.01, y, f"{v:.2f}", va="center", fontsize=8.5)
ax.axvline(0.8, color=INK2, lw=1.2, ls=(0, (6, 4))); ax.text(0.79, len(labs) - 0.3, "codes below 0.8 are merge candidates", ha="right", va="bottom", fontsize=8, color=INK2)
ax.set_yticks(ys); ax.set_yticklabels(labs); ax.set_xlim(0, 1.08); ax.set_xlabel("Two blind Opus labellers give the same code (share of patches)")
ax.xaxis.grid(True, color=GRID, zorder=0); ax.set_axisbelow(True); ax.tick_params(length=0); ax.spines["left"].set_visible(False)
ax.set_title("Private 0.3 m case study, 24 unused tiles: agreement per code", loc="left", fontsize=11, fontweight="bold", pad=16)
fig.text(0.01, -0.03, "Code (mean number of patches the two labellers gave it).", fontsize=7.5, color=INK2)
save(fig, "case_study_code_agreement.png")

# ---- 8. the process as a diagram
fig, ax = plt.subplots(figsize=(11.8, 4.2)); ax.axis("off"); ax.set_xlim(-0.05, 11.8); ax.set_ylim(0, 4.25)
COLB = {"tool": "#e3effc", "agent": "#fde5d9", "script": "#f1f1f1"}


def box(x, y, w, h, head, sub, kind):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=COLB[kind], ec=GREY, lw=0.9))
    ax.text(x + w / 2, y + h * 0.70, head, ha="center", va="center", fontsize=8.3, fontweight="bold")
    ax.text(x + w / 2, y + h * 0.33, sub, ha="center", va="center", fontsize=7.2, color=INK2)


def arrow(x0, y0, x1, y1, rad=0.0):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", color=INK2, lw=1.1, connectionstyle=f"arc3,rad={rad}"))
top, h, w, g = 2.45, 1.0, 1.74, 0.25
TOP = [("Tiles", "512 px crops;\nreference kept apart", "script"), ("Patches", "SAM 2.1 + superpixels,\nSAM 3 objects on top", "tool"),
       ("Labeller views", "plain, outlined, context\npictures + hints", "script"), ("Two blind labellers", "same tiles and guideline,\none code per patch", "agent"),
       ("Disagreement table", "agreement per code,\nconfused code pairs", "script"), ("Editor", "rewrites the\nguideline", "agent")]
for i, (a, b, k) in enumerate(TOP):
    x = 0.05 + i * (w + g); box(x, top, w, h, a, b, k)
    if i:
        arrow(x - g + 0.02, top + h / 2, x - 0.02, top + h / 2)
xl, xe = 0.05 + 3 * (w + g) + w / 2, 0.05 + 5 * (w + g) + w / 2
arrow(xe, top + h + 0.03, xl, top + h + 0.03, rad=0.22)
ax.text((xl + xe) / 2, 4.12, "repeat on the development tiles (one revision gave the whole gain)", ha="center", fontsize=7.8, color=INK2)
bot, w2, g2 = 0.42, 2.08, 0.32
BOT = [("Check on held-out tiles", "score each revision on tiles\nthe loop never saw; stop\nwhen the score stops moving", "script"),
       ("Production labelling", "one labeller per batch\nof about 3-6 tiles", "agent"), ("Validate", "every patch once, legal\ncodes, valid JSON", "script"),
       ("Finalize, regularise", "auto pre-labels merged,\nroofs squared", "script"), ("Label rasters", "GeoTIFF per image\n(class and code)", "script")]
for i, (a, b, k) in enumerate(BOT):
    x = 0.05 + i * (w2 + g2); box(x, bot, w2, h, a, b, k)
    if i:
        arrow(x - g2 + 0.02, bot + h / 2, x - 0.02, bot + h / 2)
arrow(xe, top - 0.03, 0.05 + w2 / 2, bot + h + 0.05, rad=-0.04)
for k, (nm, kk) in enumerate([("model or tool", "tool"), ("Claude subagent", "agent"), ("script in pipeline/", "script")]):
    ax.add_patch(plt.Rectangle((0.05 + k * 2.1, 0.04), 0.18, 0.16, fc=COLB[kk], ec=GREY, lw=0.6)); ax.text(0.3 + k * 2.1, 0.12, nm, fontsize=8, va="center", color=INK2)
save(fig, "process.png")
