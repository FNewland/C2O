"""Figure 7.4: slanted-edge MTF estimation on a synthetic EOSAT-1 865 nm image: image, ESF, LSF and MTF against the model.

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_07_4_slanted_edge.png at 200 dpi."""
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


m = json.load(open(AN / "ch07_mtf_budget.json"))["M8"]
d = m["demo"]
fig, axs = plt.subplots(1, 4, figsize=(7.6, 2.4))
axs[0].imshow(np.array(d["img"]), cmap="gray", aspect="auto")
axs[0].set_title("(a) 5° edge, 100 × 40 px"); axs[0].set_xticks([]); axs[0].set_yticks([])
axs[1].plot(d["centers"], d["esf"], color=INK, lw=1)
axs[1].set_title("(b) ESF, 1/4 px bins"); axs[1].set_xlabel("px"); axs[1].set_xlim(-6, 6)
axs[2].plot(d["centers"], d["lsf"], color=INK, lw=1)
axs[2].set_title("(c) LSF"); axs[2].set_xlabel("px"); axs[2].set_xlim(-6, 6)
axs[3].plot(d["truth_f"], d["truth"], color="#c55a11", lw=1.4, label="model")
axs[3].plot(d["f"], d["mtf"], color=INK, lw=1, label="estimate")
axs[3].axvline(0.5, color="#bdbdbd", lw=0.8)
axs[3].set_xlim(0, 1); axs[3].set_ylim(0, 1.05)
axs[3].set_title("(d) MTF"); axs[3].set_xlabel("cycles/px"); axs[3].legend(fontsize=7)
fig.tight_layout()
save(fig, "fig_P1_07_4_slanted_edge.png")
