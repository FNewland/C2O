"""Figure 8.4: ways of putting several bands on one focal plane (schematic): strip filters on a linear die, split frame, butcher block, filter wheel.

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_08_4_filter_layouts.png at 200 dpi."""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
P1 = HERE.parents[1]
OUT = P1 / "figures" / "out"
AN = P1 / "analysis"
OUT.mkdir(parents=True, exist_ok=True)
from matplotlib import font_manager as _fm
_FONTS = P1.parents[1] / "design" / "docs" / "assets" / "fonts"
for _f in ("Montserrat-Regular.ttf", "Montserrat-Bold.ttf", "Montserrat-Italic.ttf"):
    if (_FONTS / _f).exists():
        _fm.fontManager.addfont(str(_FONTS / _f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white",
                     "savefig.facecolor": "white", "axes.titlesize": 9.5,
                     "legend.frameon": False, "mathtext.default": "regular"})
BAND_COL = {443: "#1f4e79", 560: "#2e7d32", 665: "#c55a11", 865: "#6a1b9a"}
GREY = "#6e6e6e"
INK = "#1f1f1f"


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", OUT / name)
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
def box(ax, x, y, w, h, text, fc="#e8eef5", ec="#1f4e79", fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.015", fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK,
            fontweight="bold" if bold else "normal", wrap=True)
def arrow(ax, x0, y0, x1, y1, text=None, fs=7, color="#444444", rad=0.0):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=9, lw=1.0, color=color,
                                 connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 0.02, text, ha="center", va="bottom", fontsize=fs, color="#444444")
def blank(figsize):
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    return fig, ax


fig, axs = plt.subplots(1, 4, figsize=(7.6, 2.4))
cols = ["#1f4e79", "#2e7d32", "#c55a11", "#6a1b9a"]
ax = axs[0]
for i, c in enumerate(cols):
    ax.add_patch(plt.Rectangle((0, i * 0.25), 1, 0.22, fc=c, alpha=0.3)); ax.plot([0, 1], [i * 0.25 + 0.11] * 2, color=c, lw=2)
ax.set_title("(a) Strip filters on\nfour linear arrays\n(EOSAT-1, X-03)", fontsize=8)
ax = axs[1]
ax.add_patch(plt.Rectangle((0, 0.5), 1, 0.5, fc="#bdbdbd", alpha=0.6)); ax.text(0.5, 0.75, "RGB\nmosaic", ha="center", va="center", fontsize=7)
ax.add_patch(plt.Rectangle((0, 0), 1, 0.5, fc=cols[3], alpha=0.35)); ax.text(0.5, 0.25, "NIR", ha="center", va="center", fontsize=7)
ax.set_title("(b) Split-frame area\nsensor (Dove-class)", fontsize=8)
ax = axs[2]
pal = cols + ["#00838f", "#b8860b", "#8d6e63", "#6e6e6e"]
for i, c in enumerate(pal):
    ax.add_patch(plt.Rectangle((0, i / 8), 1, 1 / 8 - 0.01, fc=c, alpha=0.4))
ax.set_title("(c) Butcher-block filter\non area sensor\n(SuperDove-class, 8 bands)", fontsize=8)
ax = axs[3]
th = np.linspace(0, 2 * np.pi, 5)
for i, c in enumerate(cols):
    ax.add_patch(plt.Circle((0.5 + 0.28 * np.cos(th[i]), 0.5 + 0.28 * np.sin(th[i])), 0.17, fc=c, alpha=0.4, ec=INK, lw=0.5))
ax.add_patch(plt.Circle((0.5, 0.5), 0.48, fc="none", ec=INK, lw=0.8))
ax.set_title("(d) Filter wheel:\nbands in sequence\n(2 s per 90° step)", fontsize=8)
for ax in axs:
    ax.set_xlim(-0.05, 1.05); ax.set_ylim(-0.05, 1.05); ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout()
save(fig, "fig_P1_08_4_filter_layouts.png")
