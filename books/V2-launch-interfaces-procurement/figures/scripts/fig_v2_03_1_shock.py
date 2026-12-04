#!/usr/bin/env python3
"""Fig 3.1 -- shock response spectrum limits (Q = 10): launch-vehicle and co-payload MPE and the
maximum allowed from a separation system, re-tabulated from [SXRPUG] Table 4-5 and redrawn."""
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
import numpy as np
lv = [(100, 30), (1000, 1000), (10000, 1000)]
sep = [(100, 30), (1950, 2850), (10000, 2850)]
fig, ax = plt.subplots(figsize=(7.0, 4.0))
for bp, col, lab, ls in ((lv, C["a1"], "Launch vehicle and co-payload MPE", "-"), (sep, C["a2"], "Maximum from a separation system", "--")):
    f, a = zip(*bp)
    ax.loglog(f, a, color=col, lw=2, ls=ls, label=lab, marker="o", ms=4)
ff = np.logspace(2, 4, 50)
for pv in (1.0, 2.0):
    ax.loglog(ff, pv * 2 * np.pi * ff / 9.80665, color=C["lg"], lw=0.8, ls=":")
    ax.text(140, pv * 2 * np.pi * 140 / 9.80665 * 1.25, f"{pv:.0f} m/s pseudo-velocity", fontsize=7, color=C["grey"], rotation=27)
ax.set_xlim(100, 10000); ax.set_ylim(10, 5000)
ax.set_xlabel("Natural frequency (Hz)"); ax.set_ylabel("Peak acceleration response (g), Q = 10")
ax.legend(fontsize=7.8, frameon=False, loc="lower right")
save(fig, "fig_v2_03_1_shock")
