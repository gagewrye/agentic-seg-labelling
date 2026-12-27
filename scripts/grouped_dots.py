"""Held-out score chart with the rows grouped by type of test; used by make_figures.py and make_figures_rerun.py."""
import matplotlib.pyplot as plt

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"


def grouped_dots(groups, scores, ceiling, colours, title, note, height):
    """groups: [(heading, [(row label, {model: [label set, ...]})])]; scores: label set -> (pixel accuracy, mean IoU, ...)"""
    lines = []                                  # (y, text, points or None for a heading), top to bottom
    y = 0.0
    for heading, rows in groups:
        lines.append((y, heading, None)); y -= 0.85
        for label, pts in rows:
            lines.append((y, label, pts)); y -= 1
        y -= 0.35
    top, bottom = 0.5, y + 0.85
    fig, axs = plt.subplots(1, 2, figsize=(10.5, height), sharey=True, gridspec_kw=dict(wspace=0.08))
    for j, (ax, name, lim) in enumerate(zip(axs, ["Pixel accuracy", "Mean IoU (8 classes)"], [(0.60, 0.86), (0.44, 0.76)])):
        for yy, _, pts in lines:
            if pts is None:
                continue
            ax.axhline(yy, color=GRID, lw=0.6, zorder=0)
            for m, sets in pts.items():
                for s in sets:
                    ax.plot(scores[s][j], yy, "o", ms=8, color=colours[m], mec="white", mew=1.4, zorder=4)
        ax.axvline(ceiling[j], color=INK2, lw=1.2, ls=(0, (6, 4)), zorder=2)
        ax.text(ceiling[j], top + 0.1, f"patch ceiling\n{ceiling[j]:.3f}", ha="center", va="bottom", fontsize=8, color=INK2)
        ax.set_xlim(*lim); ax.set_ylim(bottom, top); ax.xaxis.grid(True, color=GRID, zorder=0); ax.set_axisbelow(True)
        ax.tick_params(length=0, labelleft=False); ax.set_yticks([]); ax.spines["left"].set_visible(False)
        ax.set_title(name, loc="left", fontsize=10.5, fontweight="bold", pad=34)
    left = -1.08                                # left edge of the row labels, in widths of the first panel
    for yy, text, pts in lines:
        axs[0].text(left if pts is None else left + 0.04, yy, text, transform=axs[0].get_yaxis_transform(), ha="left", va="center",
                    fontsize=10, color=INK if pts is None else INK2, fontweight="bold" if pts is None else "normal")
    for m, c in colours.items():
        axs[0].plot([], [], "o", ms=8, color=c, mec="white", label=f"{m} labelling")
    h = axs[0].get_position().height * height
    axs[0].legend(frameon=False, ncol=3, loc="upper left", bbox_to_anchor=(left - 0.02, -0.32 / h), fontsize=9, borderaxespad=0)
    axs[0].text(left, 1 + (1.12 + 0.17 * note.count("\n")) / h, title, transform=axs[0].transAxes, fontsize=11.5, fontweight="bold", va="bottom")
    axs[0].text(left, 1 + 0.88 / h, note, transform=axs[0].transAxes, fontsize=9, color=INK2, va="bottom")
    return fig
