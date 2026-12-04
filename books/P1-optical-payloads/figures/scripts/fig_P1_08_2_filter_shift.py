"""Figure 8.2: interference-filter blue shift against incidence angle (n* = 2.0) and the 665 nm passband at three field positions.

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_08_2_filter_shift.png at 200 dpi."""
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


s = json.load(open(AN / "ch08_spectral.json"))["S2"]
th = np.radians(np.linspace(0, 20, 200))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.0))
for b, c in BAND_COL.items():
    a1.plot(np.degrees(th), b * (1 - np.sqrt(1 - (np.sin(th) / 2.0) ** 2)), color=c, lw=1.4, label=f"{b} nm")
a1.axvline(5, color=GREY, ls="--", lw=0.8); a1.text(5.3, 9, "design CRA 5°", fontsize=7, color=GREY)
a1.axvline(s["half_field_deg"], color=GREY, ls=":", lw=0.8); a1.text(15.2, 2, "non-telecentric\nedge 14.9°", fontsize=7, color=GREY)
a1.set_xlabel("Chief-ray angle on the filter (deg)"); a1.set_ylabel("Blue shift of centre (nm)")
a1.set_title("(a) Chief ray only"); a1.legend(fontsize=7.5)
lam = np.linspace(620, 710, 600)


def passband(l0, w=30.0, n=6):
    return 0.85 * np.exp(-np.log(2) * (np.abs(lam - l0) / (w / 2)) ** n)


for key, ls, lab in (("0.00", "-", "centre of field"), ("5.00", "--", "edge, CRA 5°"), (f"{s['half_field_deg']:.2f}", ":", "edge, CRA 14.9°")):
    a2.plot(lam, passband(665 - s["665"][key]["cone_mean"]), ls=ls, color=BAND_COL[665], lw=1.3, label=lab)
a2.set_xlabel("Wavelength (nm)"); a2.set_ylabel("Transmittance")
a2.set_title("(b) 665 nm band in the f/2.8 cone"); a2.legend(fontsize=7)
fig.tight_layout()
save(fig, "fig_P1_08_2_filter_shift.png")
