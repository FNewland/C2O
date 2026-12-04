"""Figure 5.1: silicon absorption depth and the QE limit of a collection depth (data Green & Keevers 1995 via PVEducation); X-04 QE marked.

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_05_1_si_qe.png at 200 dpi."""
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


d = json.load(open(AN / "ch05_detector.json"))
lam_t = np.array([400, 440, 450, 500, 550, 560, 600, 650, 660, 670, 700, 750, 800, 850, 860, 870, 900, 950, 1000])
alpha = np.array([9.52e4, 3.11e4, 2.55e4, 1.11e4, 6.39e3, 5.78e3, 4.14e3, 2.81e3, 2.58e3, 2.38e3, 1.90e3,
                  1.30e3, 8.50e2, 5.35e2, 4.80e2, 4.32e2, 3.06e2, 1.57e2, 6.40e1])
lam = np.linspace(400, 1000, 601)
a = np.exp(np.interp(lam, lam_t, np.log(alpha)))
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.0))
ax1.semilogy(lam, 1e4 / a, color=INK, lw=1.4)
ax1.plot(lam_t, 1e4 / alpha, "o", ms=3, color=INK)
for b, c in BAND_COL.items():
    ax1.axvline(b, color=c, lw=0.8, ls="--")
    ax1.text(b + 5, 0.13, f"{b}", color=c, fontsize=7.5, rotation=90)
ax1.set_xlabel("Wavelength (nm)")
ax1.set_ylabel("Absorption depth 1/α (µm)")
ax1.set_title("(a) Silicon at 300 K")
for dd, ls in ((5, ":"), (10, "--"), (15, "-.")):
    ax2.plot(lam, 1 - np.exp(-dd * 1e-4 * a), ls=ls, color=GREY, lw=1.1, label=f"limit, d = {dd} µm")
qe = {443: 0.45, 560: 0.60, 665: 0.58, 865: 0.30}
for b, v in qe.items():
    ax2.plot(b, v, "s", color=BAND_COL[b], ms=6)
ax2.plot([], [], "s", color=INK, label="X-04 QE (EOSAT-1)")
ax2.set_ylim(0, 1.05)
ax2.set_xlabel("Wavelength (nm)")
ax2.set_ylabel("Fraction absorbed / QE")
ax2.set_title("(b) Collection depth limit and X-04")
ax2.legend(fontsize=7.5, loc="lower left")
fig.tight_layout()
save(fig, "fig_P1_05_1_si_qe.png")
