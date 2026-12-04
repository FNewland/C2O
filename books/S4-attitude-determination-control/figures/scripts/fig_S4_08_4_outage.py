#!/usr/bin/env python3
"""Figure 8.4: Growth of the MEKF knowledge 3-sigma during a star-tracker outage from NOMINAL steady state, configured gyro, simulator-effective noise and datasheet bias (analysis/ch08_mekf.py)."""
import json
import math
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
OUTDIR = VOL / "figures" / "out"
ANA = VOL / "analysis"
sys.path.insert(0, str(ANA))
for _f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]
mpl.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 10, "axes.labelsize": 10, "axes.edgecolor": "#1f1f1f",
    "axes.prop_cycle": mpl.cycler(color=C), "axes.grid": True,
    "grid.color": "#bdbdbd", "grid.linewidth": 0.5, "grid.alpha": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "legend.fontsize": 9,
    "figure.facecolor": "white", "savefig.facecolor": "white",
    "savefig.dpi": 200, "lines.linewidth": 1.8,
})


def data(ch):
    p = ANA / "out" / f"ch{ch:02d}.json"
    if not p.exists():
        raise SystemExit(f"run analysis/ch{ch:02d}_*.py --json {p} first")
    return json.loads(p.read_text())


def save(fig, name):
    out = OUTDIR / f"{name}.png"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.12, dpi=200)
    plt.close(fig)
    print("wrote", out.name)

d = data(8)
t = np.arange(len(d["coast_cfg"])) * 10 / 60
fig, ax = plt.subplots(figsize=(7, 3.9))
ax.plot(t, d["coast_cfg"], color=C[0], label="Configured gyro model")
ax.plot(t, d["coast_sim"], color=C[0], ls="--", label="ARW × 1.5 (simulator noise floor)")
ax.plot(t, d["coast_ds"], color=C[1], label="Datasheet bias 0.8 °/h (E5)")
ax.axhline(0.05, color=C[6], ls=":"); ax.text(1, 0.06, "0.05° knowledge budget", fontsize=8, color=C[6])
ax.axvline(21.5, color=C[2], lw=0.8); ax.text(21.8, 1.1, "ST1 blind arc\n(45° baffle)", fontsize=8, color=C[2])
ax.axvline(35.2, color=C[3], lw=0.8); ax.text(35.5, 0.6, "longest\neclipse", fontsize=8, color=C[3])
ax.set_xlabel("Time since last star-tracker fix (min)"); ax.set_ylabel("Knowledge 3σ (°)")
ax.set_xlim(0, 37); ax.legend(loc="upper left")
save(fig, "fig_S4_08_4_outage")
