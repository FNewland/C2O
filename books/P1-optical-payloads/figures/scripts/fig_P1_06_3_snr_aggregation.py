"""Figure 6.3: SNR at Ltyp against aggregate size per band, at the nominal and the 2.0 ms dwell, with the IOCCG-13 1 km specification.

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_06_3_snr_aggregation.png at 200 dpi."""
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


r = json.load(open(AN / "ch06_radiometry.json"))["R3"]
gsd = 33.3905
side = np.logspace(np.log10(gsd), np.log10(1500), 200)
fig, ax = plt.subplots(figsize=(6.0, 3.5))
for b, c in BAND_COL.items():
    x = r["bands"][str(b)]
    ax.loglog(side, x["snr_full"] * side / gsd, color=c, lw=1.4, label=f"{b} nm")
    ax.loglog(side, x["snr_full_2ms"] * side / gsd, color=c, lw=0.9, ls=":")
    ax.plot(1000, x["spec"], "D", color=c, ms=5, mfc="white")
ax.axvline(300, color="#bdbdbd", lw=0.8); ax.text(310, 15, "300 m", fontsize=7)
ax.axvline(1000, color="#bdbdbd", lw=0.8); ax.text(1020, 15, "1 km", fontsize=7)
ax.plot([], [], "D", color=INK, mfc="white", label="IOCCG-13 spec at 1 km")
ax.plot([], [], ":", color=INK, label="2.0 ms commanded default")
ax.set_xlabel("Aggregate side (m)")
ax.set_ylabel("SNR at L_typ")
ax.legend(fontsize=7.5, loc="upper left", ncol=2)
fig.tight_layout()
save(fig, "fig_P1_06_3_snr_aggregation.png")
