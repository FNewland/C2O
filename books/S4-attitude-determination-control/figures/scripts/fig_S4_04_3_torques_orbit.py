#!/usr/bin/env python3
"""Fig 4.3: disturbance torques along one orbit in the perfect nominal attitude, simulator model as coded
(aocs_basic._disturbance_torques, re-implemented in analysis/ch04_disturbances.py)."""
import math
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL / "analysis"))
OUT = VOL / "figures" / "out"
C = {"ink": "#1f1f1f", "a1": "#1f4e79", "a2": "#c55a11", "a3": "#2e7d32", "a4": "#6a1b9a",
     "a5": "#b8860b", "a6": "#00838f", "grey": "#6e6e6e", "light": "#bdbdbd", "band": "#e8eef5"}
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": C["ink"], "axes.labelcolor": C["ink"],
                     "xtick.color": C["ink"], "ytick.color": C["ink"],
                     "figure.facecolor": "white", "axes.facecolor": "white",
                     "savefig.facecolor": "white", "legend.frameon": False,
                     "mathtext.fontset": "dejavusans"})


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / name)

import ch04_disturbances as d

t = np.arange(0.0, d.PERIOD, 10.0)
r, v, jd = d.propagate(t)
gm = np.array([d.gmst(j) for j in jd])
S, ecl = d.torques_nominal(t, r, v, jd, gm, "S")
W, _ = d.torques_nominal(t, r, v, jd, gm, "W", field="igrf")
fig, ax = plt.subplots(figsize=(6.6, 3.6))
tm = t / 60
for k, col, lab in (("mag", C["a4"], "residual dipole"), ("srp", C["a5"], "solar pressure"),
                    ("gg", C["a3"], "gravity gradient"), ("aero", C["a1"], "aerodynamic (simulator: cp offset along +X)")):
    ax.semilogy(tm, np.linalg.norm(S[k], axis=1) + 1e-13, color=col, lw=1.0, label=lab)
ax.semilogy(tm, np.linalg.norm(W["aero"], axis=1), color=C["a1"], lw=1.0, ls="--", label="aerodynamic, offset across the flow (model W)")
e = np.where(ecl)[0]
if len(e):
    ax.axvspan(tm[e[0]], tm[e[-1]], color=C["band"], zorder=0); ax.text(tm[e[0]] + 1, 1.5e-6, "eclipse", fontsize=7.5)
ax.set_xlabel("time from epoch [min]"); ax.set_ylabel("|torque| [N m]"); ax.set_ylim(1e-11, 3e-6)
ax.set_xlim(0, tm[-1]); ax.legend(fontsize=7, loc="lower left", ncol=2)
save(fig, "fig_S4_04_3_torques_orbit.png")

