#!/usr/bin/env python3
"""Figure 6.2: Configured wheel friction torque and dissipated mechanical power against speed, with the degraded-bearing case (aocs.yaml coulomb_friction_nm, viscous_friction_nm_per_rads)."""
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

import ch05_env as E
rw = E.AOCS["reaction_wheels"]; RPM = 2 * math.pi / 60
rpm = np.linspace(-5500, 5500, 1101); w = rpm * RPM
cf, vf = rw["coulomb_friction_nm"], rw["viscous_friction_nm_per_rads"]
tf = (cf + vf * np.abs(w)) * np.sign(w); tf[np.abs(w) < 1e-3] = 0
tfd = (cf * 6 + vf * np.abs(w)) * np.sign(w)
fig, ax = plt.subplots(figsize=(7, 3.9))
ax.plot(rpm, tf * 1e6, color=C[0], label="Healthy bearing")
ax.plot(rpm, tfd * 1e6, color=C[1], ls="--", label="Degraded, d = 0.5")
ax.axvspan(-200, 200, color="#e8eef5"); ax.text(0, 20, "zero-crossing\nband", ha="center", fontsize=8)
for r in (1200, -1200):
    ax.axvline(r, color=C[6], lw=0.8, ls=":")
ax.text(1250, -22, "bias ±1200 rpm", fontsize=8, color=C[6])
ax.set_xlabel("Wheel speed (rpm)"); ax.set_ylabel("Friction torque (µN m)")
ax.legend(loc="upper left")
save(fig, "fig_S4_06_2_friction")
