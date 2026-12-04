"""Figure 8.1: EOSAT-1 bands over the IOCCG-13 typical clear-ocean TOA radiance, with the IOCCG-1 minimum channels and the water-vapour band.

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_08_1_bands.png at 200 dpi."""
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


T = {350: 74.6, 360: 72.2, 385: 61.1, 412: 78.6, 425: 69.5, 443: 70.2, 460: 68.3, 475: 61.9, 490: 53.1, 510: 45.8,
     532: 39.2, 555: 33.9, 583: 28.1, 617: 21.9, 640: 19.0, 655: 16.7, 665: 16.0, 678: 14.5, 710: 11.9, 748: 9.3,
     765: 8.3, 820: 5.9, 865: 4.5}
I1 = {"7": (407, 417), "6": (438, 448), "5": (485, 495), "4": (550, 565), "3": (704, 713), "2": (744, 757), "1": (855, 890)}
bw = {443: 20, 560: 35, 665: 30, 865: 40}
lam = sorted(T)
fig, ax = plt.subplots(figsize=(6.6, 3.4))
ax.plot(lam, [T[k] for k in lam], "o-", color=INK, ms=3, lw=1.2, label="IOCCG-13 L_typ")
for b, c in BAND_COL.items():
    ax.axvspan(b - bw[b] / 2, b + bw[b] / 2, color=c, alpha=0.25, lw=0)
    ax.text(b, 84, f"{b}\n±{bw[b]/2:g}", ha="center", fontsize=7, color=c)
for k, (a, b) in I1.items():
    ax.plot([a, b], [3, 3], color=GREY, lw=4, solid_capstyle="butt")
    ax.text((a + b) / 2, 5.5, k, ha="center", fontsize=7, color=GREY)
ax.text(352, 5.5, "IOCCG-1 channels", fontsize=7, color=GREY)
ax.axvspan(567, 637, ymin=0, ymax=0.06, color="#b8860b", alpha=0.6, lw=0)
ax.text(570, 9, "H₂O band\n567–637", fontsize=6.5, color="#b8860b")
ax.set_xlim(345, 900); ax.set_ylim(0, 95)
ax.set_xlabel("Wavelength (nm)")
ax.set_ylabel("TOA radiance (W m⁻² µm⁻¹ sr⁻¹)")
ax.legend(fontsize=7.5, loc="center right")
fig.tight_layout()
save(fig, "fig_P1_08_1_bands.png")
