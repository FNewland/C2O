#!/usr/bin/env python3
"""Figure 9.3 -- state of charge over one steady orbit (EOL, worst beta):
simulator taper law vs CC-CV on the equivalent circuit at 33.6 V and 32.0 V;
charge current in the lower panel. Data: ch09_cccv.json (ch09_cccv.py)."""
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
d = json.loads((AN / "ch09_cccv.json").read_text())["traces"]
a = np.array(d["A"]); b1 = np.array(d["B33.6"]); b2 = np.array(d["B32.0"])
t0 = a[0, 0]
fig, ax = plt.subplots(2, 1, figsize=(6.6, 4.6), sharex=True)
ax[0].plot((a[:, 0] - t0) / 60, a[:, 1], color=C[0], label="simulator law (energy SoC, taper above 90 %)")
ax[0].plot((b1[:, 0] - t0) / 60, b1[:, 1], color=C[1], label="CC–CV to 33.6 V (charge SoC)")
ax[0].plot((b2[:, 0] - t0) / 60, b2[:, 1], color=C[2], label="CC–CV to 32.0 V (charge SoC)")
ts = (1 - 0.35756) * 94.488
for x in ax: x.axvspan(ts, 94.488, color="#eeeeee", lw=0)
ax[0].set_ylabel("State of charge (%)"); ax[0].legend(fontsize=7.5, loc="lower right"); ax[0].set_ylim(65, 101)
ax[1].plot((b1[:, 0] - t0) / 60, b1[:, 3], color=C[1]); ax[1].plot((b2[:, 0] - t0) / 60, b2[:, 3], color=C[2])
ax[1].axhline(0.175, color=C[6], lw=0.8, ls=":"); ax[1].text(62, 0.25, "C/20 cut-off", fontsize=7.5, color=C[6])
ax[1].set_ylabel("Battery current (A)"); ax[1].set_xlabel("Time from eclipse exit (min)")
ax[1].text(ts + 3, -0.5, "eclipse", fontsize=8, color=C[6])
fig.tight_layout(); save(fig, "fig_s3_09_3_cccv")
