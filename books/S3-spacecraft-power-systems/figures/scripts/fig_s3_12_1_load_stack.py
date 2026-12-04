#!/usr/bin/env python3
"""Figure 12.1 -- load by line over one EOSAT-1 orbit, nominal profile with
three captures, built from the power_budget.py timeline conventions
(captures at 900/1500/2100 s, cooler 300-1600 s, one HIGH-tier pass with
the 300 s hold, LOW-tier commanding 25 % of each 600 s block outside the
pass). Constructed timeline; values from eps.yaml, aocs.yaml."""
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
T = 94.488 * 60; t = np.arange(0, T, 5.0)
obc = np.full_like(t, 6.0); rx = np.full_like(t, 1.5)
cap = np.zeros_like(t, dtype=bool)
for c in (900, 1500, 2100): cap |= np.abs(t - c) < 60
aocs = np.where(cap, 15.0, 9.0); pl = np.where(cap, 5.5, 2.4)
cool = np.where((t > 300) & (t < 1600), 15.0, 0.0)
pas = (t > 3600) & (t < 3600 + 450 + 300)
cmd = (~pas) & ((t % 600) < 150)
tx = np.where(pas, 11.0, np.where(cmd, 5.0, 0.0))
fig, ax = plt.subplots(figsize=(6.8, 3.6))
ax.stackplot(t / 60, obc, rx, aocs, pl, cool, tx, colors=[C[0], C[5], C[2], C[4], C[1], C[3]],
             labels=["OBC + PDU 6 W", "receive 1.5 W", "AOCS 9 / 15 W", "payload 2.4 / 5.5 W", "FPA cooler 15 W", "S-band TX 5 / 11 W"], alpha=0.85)
ax.axhline(45.67, color="k", lw=0.8, ls="--"); ax.text(1, 43.2, "orbit-average generation, EOL worst \u03b2: 45.7 W", fontsize=7)
ax.set_xlabel("Time in orbit (min)"); ax.set_ylabel("Load (W)"); ax.set_xlim(0, 94.5); ax.set_ylim(0, 64)
ax.legend(fontsize=6.8, loc="upper center", ncol=3)
save(fig, "fig_s3_12_1_load_stack")
