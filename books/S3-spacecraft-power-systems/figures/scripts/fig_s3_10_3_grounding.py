#!/usr/bin/env python3
"""Figure 10.3 -- grounding schemes for the power return: (a) single-point
ground with isolated returns, (b) distributed (multipoint) ground through
the structure, (c) the hybrid EOSAT-1 baseline proposed in section 10.4.
Schematic."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
AN = VOL / "analysis" / "out"
FIG = VOL / "figures" / "out"
FIG.mkdir(parents=True, exist_ok=True)
_FONTS = VOL.parents[1] / "design" / "docs" / "assets" / "fonts"
for _f in sorted(_FONTS.glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
plt.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9.5, "axes.titlesize": 10.5, "axes.labelsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#e3e3e3", "grid.linewidth": 0.6, "figure.facecolor": "white",
    "axes.facecolor": "white", "legend.frameon": False, "savefig.facecolor": "white"})
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]


def save(fig, name):
    fig.savefig(FIG / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", FIG / f"{name}.png")

fig, axs = plt.subplots(1, 3, figsize=(7.8, 3.0))
titles = ["(a) Single-point", "(b) Distributed", "(c) EOSAT-1 (proposed)"]
for k, ax in enumerate(axs):
    ax.set_axis_off(); ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_title(titles[k], loc="left", fontsize=9)
    ax.plot([0.5, 9.5], [1, 1], color=C[6], lw=4, solid_capstyle="butt"); ax.text(5, 0.2, "structure (chassis)", ha="center", fontsize=7, color=C[6])
    ax.add_patch(plt.Rectangle((0.5, 6.5), 2.2, 2.2, fc="#fdf0e6", ec=C[1])); ax.text(1.6, 7.6, "PDM\n+ return\nbus", ha="center", va="center", fontsize=6.5)
    for j, x in enumerate((4.2, 6.4, 8.6)):
        ax.add_patch(plt.Rectangle((x - 0.8, 6.5), 1.6, 1.6, fc="#e8eef5", ec=C[0])); ax.text(x, 7.3, f"U{j+1}", ha="center", va="center", fontsize=7)
        ax.plot([2.7, x - 0.8], [6.9 - 0.25 * j, 6.9 - 0.25 * j], color="k", lw=0.8, ls="-")
        if k == 1:
            ax.plot([x, x], [6.5, 1], color="k", lw=0.8, ls="--")
        if k == 2:
            ax.plot([x + 0.5, x + 0.5], [6.5, 1], color=C[2], lw=0.8, ls=":")
    if k in (0, 2):
        ax.plot([1.6, 1.6], [6.5, 1], color="k", lw=1.2); ax.text(1.8, 3.5, "single\nreturn-to-\nchassis\nlink", fontsize=6.3)
    if k == 1:
        ax.text(4.5, 4.0, "returns through\nstructure", fontsize=6.5)
    if k == 2:
        ax.text(5.6, 4.0, "chassis bonds\n(no return current)", fontsize=6.3, color=C[2])
axs[0].text(4.5, 5.2, "dedicated returns", fontsize=6.5)
save(fig, "fig_s3_10_3_grounding")
