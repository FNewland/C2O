"""Figure 5.2: CCD and CMOS readout chains compared (schematic).

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_05_2_ccd_cmos.png at 200 dpi."""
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


from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(7.2, 3.2))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")


def box(x, y, w, h, t, fc="#e8eef5"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.08", fc=fc, ec=INK, lw=0.8))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=6.8)


def arrow(x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", lw=0.8, color=INK))


ax.text(0.05, 5.6, "CCD linear array", fontsize=9, weight="bold")
for i in range(6):
    ax.add_patch(plt.Rectangle((0.2 + i * 0.45, 4.5), 0.4, 0.5, fc="#fdf0e6", ec=INK, lw=0.6))
ax.text(1.55, 5.1, "photodiodes (charge)", ha="center", fontsize=7)
for i in range(6):
    ax.add_patch(plt.Rectangle((0.2 + i * 0.45, 3.9), 0.4, 0.35, fc="white", ec=INK, lw=0.6))
ax.text(1.55, 3.6, "transfer gate, then serial register (8192 shifts)", ha="center", fontsize=7)
arrow(2.9, 4.07, 3.4, 4.07)
box(3.4, 3.8, 1.2, 0.55, "output node\n+ amplifier")
arrow(4.6, 4.07, 5.1, 4.07)
box(5.1, 3.8, 1.1, 0.55, "CDS")
arrow(6.2, 4.07, 6.7, 4.07)
box(6.7, 3.8, 1.1, 0.55, "ADC 12 bit", fc="#e6f2e6")
arrow(7.8, 4.07, 8.3, 4.07)
box(8.3, 3.8, 1.5, 0.55, "off-chip FPGA:\noffset, packing")
ax.text(0.05, 2.5, "CMOS linear array", fontsize=9, weight="bold")
for i in range(6):
    ax.add_patch(plt.Rectangle((0.2 + i * 0.45, 1.4), 0.4, 0.5, fc="#fdf0e6", ec=INK, lw=0.6))
    ax.add_patch(plt.Rectangle((0.28 + i * 0.45, 1.45), 0.24, 0.16, fc="white", ec=INK, lw=0.4))
ax.text(1.55, 2.05, "pixel = diode + amplifier (3T/4T)", ha="center", fontsize=7)
for i in range(6):
    ax.add_patch(plt.Rectangle((0.2 + i * 0.45, 0.8), 0.4, 0.35, fc="#e6f2e6", ec=INK, lw=0.6))
ax.text(1.55, 0.5, "column CDS + column ADCs (parallel)", ha="center", fontsize=7)
arrow(2.9, 0.97, 3.4, 0.97)
box(3.4, 0.7, 1.2, 0.55, "digital mux")
arrow(4.6, 0.97, 5.1, 0.97)
box(5.1, 0.7, 2.7, 0.55, "on-chip LVDS serialiser\n(digital out)")
arrow(7.8, 0.97, 8.3, 0.97)
box(8.3, 0.7, 1.5, 0.55, "FPGA: FPN and\nDSNU correction")
ax.text(5.2, 5.25, "one analogue chain per output: low read noise,\ncharge transfer efficiency matters", fontsize=7, color=GREY)
ax.text(5.2, 2.15, "many slow parallel chains: low power, no CTE,\npixel-level fixed-pattern noise", fontsize=7, color=GREY)
save(fig, "fig_P1_05_2_ccd_cmos.png")
