#!/usr/bin/env python3
"""Fig 3.3 -- margin in dB of GEVS workmanship over MPE + 3 dB, and of the protoflight envelope
over MPE + 3 dB, against frequency (same data as Fig 3.2)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
for f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#1f1f1f", "axes.labelcolor": "#1f1f1f", "figure.facecolor": "white",
    "axes.facecolor": "white", "savefig.facecolor": "white", "axes.grid": False})
C = {"ink": "#1f1f1f", "a1": "#1f4e79", "a2": "#c55a11", "a3": "#2e7d32", "a4": "#6a1b9a",
     "grey": "#6e6e6e", "lg": "#bdbdbd", "band": "#e8eef5", "band2": "#fdf0e6"}
def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")
import sys, numpy as np
sys.path.insert(0, str(REPO / "tools" / "testlevels" / "src"))
from c2o_testlevels import PSD, random_level
mpe = PSD.from_points([(20, .01), (50, .015), (700, .015), (800, .03), (925, .03), (2000, .00644)])
mpe3 = PSD.from_points([(20, .02), (50, .03), (700, .03), (800, .06), (925, .06), (2000, .01288)])
wm = PSD.from_points([(20, .01), (80, .04), (500, .04), (2000, .01)])
env = random_level(mpe, "protoflight", "gevs")
f = np.logspace(np.log10(20), np.log10(2000), 4000)
d1 = 10 * np.log10(wm(f) / mpe3(f)); d2 = 10 * np.log10(env.psd(f) / mpe3(f))
fig, ax = plt.subplots(figsize=(7.0, 3.6))
ax.axhline(0, color=C["ink"], lw=0.8)
ax.fill_between(f, d1, 0, where=d1 < 0, color=C["band2"], lw=0)
ax.semilogx(f, d1, color=C["a3"], lw=1.6, label="GEVS workmanship relative to MPE + 3 dB")
ax.semilogx(f, d2, color=C["a1"], lw=2.0, label="Protoflight envelope relative to MPE + 3 dB")
k = d1.argmin()
ax.plot([f[k]], [d1[k]], "o", color=C["a2"], ms=5)
ax.text(f[k] * 0.62, d1[k] - 0.2, f"{d1[k]:.2f} dB at {f[k]:.0f} Hz", fontsize=7.8, ha="right", va="top")
ax.set_xlim(20, 2000); ax.set_ylim(-5, 2)
ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Level difference (dB)")
ax.legend(fontsize=7.6, frameon=False, loc="lower left")
save(fig, "fig_v2_03_3_margin")
