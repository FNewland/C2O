#!/usr/bin/env python3
"""Fig 3.1: quaternion norm drift without renormalisation, h = 0.5 s, 1 deg/s (analysis/ch03_rigid_body.py)."""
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

import ch03_rigid_body as rb

t, nd = rb.norm_drift()
fig, ax = plt.subplots(figsize=(6.0, 3.3))
for k, col, lab in (("euler", C["a2"], "explicit Euler"), ("rk4", C["a1"], "RK4, no renormalisation"),
                    ("expmap", C["a3"], "exponential map")):
    y = np.abs(nd[k] - 1) + 1e-17
    ax.semilogy(t / 60, y, color=col, lw=1.0, label=lab)
ax.axhline(1e-3, color=C["grey"], lw=0.6, ls="--"); ax.text(1, 1.5e-3, "10⁻³", fontsize=7.5, color=C["grey"])
ax.axhline(2.2e-16, color=C["light"], lw=0.6, ls=":"); ax.text(40, 4e-16, "double-precision ε", fontsize=7, color=C["grey"])
ax.set_xlabel("time [min]"); ax.set_ylabel("| |q| − 1 |"); ax.set_ylim(1e-17, 1)
ax.legend(loc="center right", fontsize=7.5)
save(fig, "fig_S4_03_1_norm_drift.png")

