"""Figure 8.3: four-line EOSAT-1 focal plane with strip filters (X-03, line spacing from Chapter 8), plan and section.

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_08_3_fpa_layout.png at 200 dpi."""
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


s = json.load(open(AN / "ch08_spectral.json"))["S4"]
sp = s["spacing_um"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.0), gridspec_kw={"width_ratios": [1.3, 1]})
for i, b in enumerate((443, 560, 665, 865)):
    y = i * sp
    a1.add_patch(plt.Rectangle((0, y - sp / 2 + 25), 1000, sp - 50, fc=BAND_COL[b], alpha=0.25, ec="none"))
    a1.add_patch(plt.Rectangle((0, y - 2.75), 1000, 5.5, fc=BAND_COL[b], ec="none"))
    a1.text(1010, y, f"{b} nm line", va="center", fontsize=7.5, color=BAND_COL[b])
    if i < 3:
        a1.add_patch(plt.Rectangle((0, y + sp / 2 - 25), 1000, 50, fc="#1f1f1f", alpha=0.7, ec="none"))
a1.annotate("", xy=(-40, sp), xytext=(-40, 0), arrowprops=dict(arrowstyle="<->", lw=0.8))
a1.text(-60, sp / 2, f"{sp:.0f} µm\n= {s['spacing_px']} px", ha="right", va="center", fontsize=7)
a1.annotate("", xy=(500, 3 * sp + 120), xytext=(500, -120), arrowprops=dict(arrowstyle="->", lw=0.8, color=GREY))
a1.text(520, -110, "image motion (along track)", fontsize=7, color=GREY)
a1.text(0, 3 * sp + 110, "8192 px × 5.5 µm = 45.056 mm across track (first 1 mm shown)", fontsize=7)
a1.set_xlim(-300, 1250); a1.set_ylim(-160, 3 * sp + 160); a1.axis("off")
a1.set_title("(a) Plan: lines, strip filters, black masks")
g = s["gap_mm"] * 1000
a2.add_patch(plt.Rectangle((0, 0), 600, 30, fc="#bdbdbd", ec=INK, lw=0.6)); a2.text(610, 10, "silicon die", fontsize=7)
a2.add_patch(plt.Rectangle((0, 30 + g), 600, 40, fc="#e8eef5", ec=INK, lw=0.6)); a2.text(610, 40 + g, "filter substrate\n(strips underneath)", fontsize=7)
x0 = 150
a2.plot([x0 - g / 5.6, x0, x0 + g / 5.6], [30 + g, 30, 30 + g], color="#c55a11", lw=1)
a2.annotate("", xy=(x0 + g / 5.6, 30 + g + 52), xytext=(x0 - g / 5.6, 30 + g + 52), arrowprops=dict(arrowstyle="<->", lw=0.7))
a2.text(x0, 30 + g + 60, f"footprint g/N = {s['footprint_um']:.0f} µm", ha="center", fontsize=7)
a2.text(x0 + 70, 30 + g / 2, f"gap g = {g:.0f} µm", fontsize=7)
a2.set_xlim(-20, 900); a2.set_ylim(-20, 500); a2.axis("off")
a2.set_title("(b) Section: f/2.8 cone through the gap")
fig.tight_layout()
save(fig, "fig_P1_08_3_fpa_layout.png")
