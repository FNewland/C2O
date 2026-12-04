#!/usr/bin/env python3
"""Figure 12.3 -- sustainable imaging duty (fraction of the orbit in the
imaging configuration with the 1.10 margin ratio) against beta for four
array ages, with the sunlit-fraction and thermal limits. Data: ch12_duty.json."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
AN = VOL / "analysis" / "out"
FIG = VOL / "figures" / "out"
FIG.mkdir(parents=True, exist_ok=True)
_FONTS = VOL.parents[1] / "design" / "docs" / "assets" / "fonts"
for _f in sorted(_FONTS.glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
plt.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9.5, "axes.titlesize": 10.5, "axes.labelsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#e3e3e3", "grid.linewidth": 0.6, "figure.facecolor": "white",
    "axes.facecolor": "white", "legend.frameon": False, "savefig.facecolor": "white"})
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]


def save(fig, name):
    fig.savefig(FIG / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", FIG / f"{name}.png")

import numpy as np
d = json.loads((AN / "ch12_duty.json").read_text()); c = d["curves"]
b = np.array(c["beta"])
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for k, age in enumerate((0.0, 1.5, 3.0, 5.0)):
    ax.plot(b, np.array(c[f"age_{age}"]) * 100, color=C[k], label=f"{age:g} years")
ax.axhline(32, color=C[1], ls=":", lw=1); ax.text(-31.8, 33.5, "thermal limit 32 %", fontsize=7, color=C[1])
ax.axhline(64.2, color=C[6], ls="--", lw=0.8); ax.text(-31.8, 59.5, "sunlit fraction (ocean colour needs daylight)", fontsize=7, color=C[6])
ax.axvspan(-30.66, -20.62, color=C[2], alpha=0.07, lw=0); ax.text(-25.6, 3, "EOSAT-1 \u03b2 range", fontsize=7, color=C[2], ha="center")
ax.set_xlabel("\u03b2 (deg)"); ax.set_ylabel("Imaging duty at margin ratio 1.10 (%)"); ax.set_ylim(0, 100)
ax.legend(fontsize=7.5, loc="lower right", title="array age", title_fontsize=7.5)
save(fig, "fig_s3_12_3_duty")
