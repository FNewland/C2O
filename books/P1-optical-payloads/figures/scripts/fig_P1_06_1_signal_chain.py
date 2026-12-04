"""Figure 6.1: radiometric chain from the scene to the digital number, with the EOSAT-1 quantity at each stage (443 nm, Ltyp).

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_06_1_signal_chain.png at 200 dpi."""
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
r = json.load(open(AN / "ch06_radiometry.json"))
s = r["R2"]["hand_443"]
fig, ax = plt.subplots(figsize=(7.4, 2.4))
ax.set_xlim(0, 15); ax.set_ylim(0, 3.2); ax.axis("off")
stages = [("Sun + scene\n(reflectance)", "E₀ cos θ, ρ"),
          ("Atmosphere\n(Rayleigh, aerosol)", f"L_TOA = 70.2\nW m⁻² µm⁻¹ sr⁻¹"),
          ("Optics\nA_ap, τ = 0.65", f"E = {s['E']*1e3:.1f}\nmW m⁻²"),
          ("Pixel\np² = 30.25 µm²", f"P = {s['P_pixel_W']*1e12:.2f} pW"),
          ("Detector\nt = 4.098 ms, QE", f"{s['photons']:.0f} γ →\n{s['electrons']:.0f} e⁻"),
          ("ADC\n9.77 e⁻/DN", f"{s['electrons']/9.765625:.0f} DN")]
for i, (t, q) in enumerate(stages):
    x = 0.2 + i * 2.45
    ax.add_patch(FancyBboxPatch((x, 1.5), 2.0, 1.1, boxstyle="round,pad=0.03,rounding_size=0.1", fc="#e8eef5", ec=INK, lw=0.8))
    ax.text(x + 1.0, 2.05, t, ha="center", va="center", fontsize=7.5)
    ax.text(x + 1.0, 0.9, q, ha="center", va="center", fontsize=7.5, color="#c55a11")
    if i < len(stages) - 1:
        ax.annotate("", xy=(x + 2.4, 2.05), xytext=(x + 2.05, 2.05), arrowprops=dict(arrowstyle="->", lw=0.9))
save(fig, "fig_P1_06_1_signal_chain.png")
