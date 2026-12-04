#!/usr/bin/env python3
"""Fig 3.3: spin about the intermediate principal axis of the configured tensor (analysis/ch03_rigid_body.py)."""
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

t, W, ev = rb.tennis_racket()
fig, ax = plt.subplots(figsize=(6.4, 3.2))
for k, (col, lab) in enumerate(((C["a3"], f"ω$_1$ (min, {ev[0]:.3f} kg m²)"), (C["a1"], f"ω$_2$ (mid, {ev[1]:.3f} kg m²)"),
                                (C["a2"], f"ω$_3$ (max, {ev[2]:.3f} kg m²)"))):
    ax.plot(t, W[:, k], color=col, lw=1.0, label=lab)
ax.axhline(0, color=C["light"], lw=0.6)
ax.set_xlabel("time [s]"); ax.set_ylabel("body rate [rad/s]")
ax.set_xlim(0, 400); ax.legend(loc="lower right", fontsize=7.5, ncol=1)
save(fig, "fig_S4_03_3_tennis_racket.png")

