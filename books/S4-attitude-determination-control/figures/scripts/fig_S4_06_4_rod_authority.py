#!/usr/bin/env python3
"""Figure 6.4: Largest magnetorquer torque available about each body axis over one nadir-pointing orbit, three 1.6 A m2 rods in the simulator's tilted-dipole field (analysis/ch06_actuators.py)."""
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

d = data(6); t = np.array(d["mtq_t"]) / 60; T = np.array(d["mtq_tau"]) * 1e6
fig, ax = plt.subplots(figsize=(7, 3.9))
for i, n in enumerate("XYZ"):
    ax.plot(t, T[:, i], label=f"About body {n}")
ax.axhline(1.12, color=C[6], ls="--", lw=1); ax.text(1, 3, "worst-case disturbance sum 1.12 µN m", fontsize=8, color=C[6])
ax.set_xlabel("Time from ascending node (min)"); ax.set_ylabel("Available torque (µN m)")
ax.set_ylim(0, 120); ax.legend(loc="upper right", ncol=3)
save(fig, "fig_S4_06_4_rod_authority")
