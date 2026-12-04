"""Figure 6.4: well fill against radiance per band at 4.098 ms, with Ltyp, Lhigh and Lmax marked.

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_06_4_well_fill.png at 200 dpi."""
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


r = json.load(open(AN / "ch06_radiometry.json"))
R2, R4 = r["R2"], r["R4"]
LT = {443: 70.2, 560: 33.9, 665: 16.0, 865: 4.5}
LM = {443: 664, 560: 643, 665: 536, 865: 333}
fig, ax = plt.subplots(figsize=(6.0, 3.5))
L = np.logspace(0, 3, 300)
for b, c in BAND_COL.items():
    resp = R2[str(b)]["responsivity_e_per_L"]
    ax.loglog(L, np.minimum(L * resp, 40000) / 40000, color=c, lw=1.4, label=f"{b} nm")
    ax.plot(LT[b], LT[b] * resp / 40000, "o", color=c, ms=5)
    ax.plot(R4[str(b)]["Lhigh"], R4[str(b)]["Lhigh_fill"], "^", color=c, ms=5)
    ax.plot(LM[b], 1.0, "x", color=c, ms=6)
ax.axhline(1.0, color=INK, lw=0.8, ls="--")
ax.text(1.2, 1.12, "full well 40 000 e⁻", fontsize=7.5)
ax.plot([], [], "o", color=INK, label="L_typ"); ax.plot([], [], "^", color=INK, label="L_high")
ax.plot([], [], "x", color=INK, label="L_max (clipped)")
ax.set_xlabel("Band radiance (W m⁻² µm⁻¹ sr⁻¹)")
ax.set_ylabel("Fraction of full well")
ax.set_ylim(0.005, 2)
ax.legend(fontsize=7.5, loc="lower right", ncol=2)
fig.tight_layout()
save(fig, "fig_P1_06_4_well_fill.png")
