"""Figure 7.1: component and system MTF to the detector Nyquist frequency, across and along track (443 and 865 nm).

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_07_1_mtf_budget.png at 200 dpi."""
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


c = json.load(open(AN / "ch07_mtf_budget.json"))["M1"]["curves"]
nu = np.array(c["nu"])
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.1), sharey=True)
for ax, key, title in ((axs[0], "across", "(a) Across track"), (axs[1], "along", "(b) Along track")):
    ax.plot(nu, c["detector"], color=GREY, ls="--", lw=1, label="detector (5.5 µm)")
    ax.plot(nu, c["aberration"], color=GREY, ls="-.", lw=1, label="aberration A-01")
    ax.plot(nu, c["jitter"], color=GREY, ls=":", lw=1, label="jitter 0.1 px")
    if key == "along":
        ax.plot(nu, c["smear"], color="#b8860b", ls="--", lw=1, label="smear 0.864 px")
    for b in (443, 865):
        ax.plot(nu, c[f"diff_{b}"], color=BAND_COL[b], lw=0.8, ls=(0, (1, 1)))
        ax.plot(nu, c[f"{key}_{b}"], color=BAND_COL[b], lw=1.7, label=f"system {b} nm")
    ax.axvline(0.5, color="#bdbdbd", lw=0.8)
    ax.set_xlabel("Spatial frequency (cycles/pixel)")
    ax.set_title(title)
    ax.set_xlim(0, 0.52); ax.set_ylim(0, 1.02)
axs[0].set_ylabel("MTF")
axs[1].legend(fontsize=7, loc="lower left")
fig.tight_layout()
save(fig, "fig_P1_07_1_mtf_budget.png")
