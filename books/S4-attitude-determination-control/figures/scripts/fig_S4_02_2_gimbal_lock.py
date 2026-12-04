#!/usr/bin/env python3
"""Fig 2.2: Euler-angle rates of a 3-2-1 sequence per unit body rate as pitch approaches 90 deg (synthetic)."""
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

th = np.radians(np.linspace(0, 89, 500))
fig, ax = plt.subplots(figsize=(6.0, 3.4))
# body rate of 1 deg/s about body x and about body z, at roll = 0:
# yaw_dot = (sin(phi) w_y + cos(phi) w_z)/cos(theta); roll_dot = w_x + tan(theta)(...)
ax.semilogy(np.degrees(th), 1 / np.cos(th), color=C["a1"], label="yaw rate per unit body z rate, 1/cos θ")
ax.semilogy(np.degrees(th), np.tan(th) + 1e-9, color=C["a2"], label="roll rate per unit body z rate, tan θ")
ax.axvspan(80, 90, color=C["band"])
ax.text(80.5, 30, "rates exceed 6× the\nbody rate above 80°", fontsize=7.5)
ax.set_xlabel("pitch angle θ [deg]"); ax.set_ylabel("Euler angle rate / body rate")
ax.set_xlim(0, 90); ax.set_ylim(1e-2, 100)
ax.legend(loc="upper left", fontsize=7.5)
save(fig, "fig_S4_02_2_gimbal_lock.png")

