"""Figure 6.2: IOCCG-13 Table 4.1 typical, high and maximum TOA radiances (values redrawn) with the EOSAT-1 bands and their saturation radiance.

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_06_2_ltyp.png at 200 dpi."""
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


T = {350: (74.6, 356), 360: (72.2, 376), 385: (61.1, 381), 412: (78.6, 602), 425: (69.5, 585), 443: (70.2, 664),
     460: (68.3, 724), 475: (61.9, 722), 490: (53.1, 686), 510: (45.8, 663), 532: (39.2, 651), 555: (33.9, 643),
     583: (28.1, 624), 617: (21.9, 582), 640: (19.0, 564), 655: (16.7, 535), 665: (16.0, 536), 678: (14.5, 519),
     710: (11.9, 489), 748: (9.3, 447), 765: (8.3, 430), 820: (5.9, 393), 865: (4.5, 333)}
LH = {412: 125, 443: 101, 490: 78, 510: 66, 555: 52, 665: 38, 765: 19, 865: 16}
r = json.load(open(AN / "ch06_radiometry.json"))["R4"]
lam = sorted(T)
fig, ax = plt.subplots(figsize=(6.4, 3.5))
ax.semilogy(lam, [T[k][0] for k in lam], "o-", color=INK, ms=3, lw=1.2, label="L_typ (clear-sky ocean)")
ax.semilogy(lam, [T[k][1] for k in lam], "s-", color=GREY, ms=3, lw=1.0, label="L_max (albedo 1.1 cloud)")
ax.semilogy(sorted(LH), [LH[k] for k in sorted(LH)], "^", color="#2e7d32", ms=4, label="L_high (valid-ocean upper bound)")
bw = {443: 20, 560: 35, 665: 30, 865: 40}
for b, c in BAND_COL.items():
    ax.axvspan(b - bw[b] / 2, b + bw[b] / 2, color=c, alpha=0.18, lw=0)
    ax.plot(b, r[str(b)]["L_sat"], "_", color=c, ms=14, mew=2.2)
ax.plot([], [], "_", color=INK, ms=12, mew=2, label="EOSAT-1 saturation at 4.098 ms")
ax.set_xlabel("Wavelength (nm)")
ax.set_ylabel("Radiance (W m⁻² µm⁻¹ sr⁻¹)")
ax.legend(fontsize=7.5, loc="lower left")
fig.tight_layout()
save(fig, "fig_P1_06_2_ltyp.png")
