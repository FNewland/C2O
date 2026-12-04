"""Figure 7.2: jitter MTF at Nyquist against rms jitter (Gaussian), with the A-02 allocation and three sinusoidal cases.

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_07_2_jitter.png at 200 dpi."""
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


m = json.load(open(AN / "ch07_mtf_budget.json"))["M4"]
fig, ax = plt.subplots(figsize=(5.6, 3.3))
ax.plot(m["curve_sigma_px"], m["curve_mtf_nyq"], color=INK, lw=1.5, label="random jitter, exp(−2π²σ²ν²)")
ax.axvline(0.1, color="#c55a11", ls="--", lw=0.9)
ax.text(0.105, 0.6, "A-02 allocation\n0.10 px = 6.5 µrad", fontsize=7.5, color="#c55a11")
for f, mk in (("50.0", "o"), ("500.0", "s"), ("5000.0", "^")):
    v = m[f]
    ax.errorbar(0.2 / math.sqrt(2), v["mean"], yerr=[[v["mean"] - v["min"]], [v["max"] - v["mean"]]], fmt=mk,
                color="#1f4e79", ms=5, capsize=2, label=f"sine 0.2 px amplitude, {float(f):.0f} Hz")
ax.set_xlabel("RMS line-of-sight jitter within one dwell (pixels)")
ax.set_ylabel("MTF at Nyquist")
ax.set_ylim(0.5, 1.01)
ax.legend(fontsize=7, loc="lower left")
fig.tight_layout()
save(fig, "fig_P1_07_2_jitter.png")
