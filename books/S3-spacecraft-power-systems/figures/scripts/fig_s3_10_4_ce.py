#!/usr/bin/env python3
"""Figure 10.4 -- harmonic input current of a 15 W point-of-load converter
at the bus terminals, with an input capacitor only and with an added LC
stage, against an ILLUSTRATIVE limit line (not ECSS-E-ST-20-07's).
Data: ch10_emc.json (ch10_emc.py)."""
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
d = json.loads((AN / "ch10_emc.json").read_text())["spectrum"]
f = np.array(d["f"])
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.semilogx(f, d["a"], "o", ms=2, color=C[1], label="input capacitor only")
ax.semilogx(f, d["b"], "o", ms=2, color=C[0], label="with 4.7 \u00b5H / 10 \u00b5F stage")
lim_f = np.array([1.5e5, 2e6, 6e7]); lim = np.array([50.0, 30.0, 20.0])
ax.semilogx(lim_f, lim, color=C[6], ls="--", lw=1, label="illustrative project limit")
ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Harmonic current (dB\u00b5A)")
ax.legend(fontsize=7.5); ax.set_ylim(-60, 80); ax.grid(True, which="both", color="#eeeeee")
save(fig, "fig_s3_10_4_ce")
