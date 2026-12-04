#!/usr/bin/env python3
"""Figure 4.2: radiosity network for a three-surface grey diffuse enclosure (schematic).

Output: figures/out/fig_S2_04_2_radiosity.png. CC BY 4.0.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS, SERIES  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

apply_style()
AN = VOL / "analysis"
OUT = VOL / "figures" / "out"


def save(fig, name):
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight")
    print(p)
fig, ax = plt.subplots(figsize=(8, 5))
ax.axis("off")
Eb = {1: (0.5, 4.2), 2: (9.5, 4.2), 3: (5.0, 0.2)}
J = {1: (2.4, 3.6), 2: (7.6, 3.6), 3: (5.0, 1.6)}


def res(p, q, lab, col):
    ax.plot([p[0], q[0]], [p[1], q[1]], color=col, lw=1.2)
    m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    ax.add_patch(plt.Rectangle((m[0] - 0.28, m[1] - 0.12), 0.56, 0.24, facecolor="white", edgecolor=col, lw=1.2, zorder=3))
    ax.text(m[0], m[1] + 0.32, lab, ha="center", fontsize=8.5, color=col)


for i in (1, 2, 3):
    res(Eb[i], J[i], f"(1-ε{i})/(ε{i}A{i})", COLORS["accent_2"])
res(J[1], J[2], "1/(A1 F12)", COLORS["accent"])
res(J[1], J[3], "1/(A1 F13)", COLORS["accent"])
res(J[2], J[3], "1/(A2 F23)", COLORS["accent"])
for i in (1, 2, 3):
    ax.plot(*Eb[i], "s", color=COLORS["ink"], ms=9)
    ax.text(Eb[i][0], Eb[i][1] - 0.35 if i != 3 else Eb[i][1] - 0.3, f"E_b{i} = σT{i}⁴", ha="center", fontsize=9)
    ax.plot(*J[i], "o", color=COLORS["ink"], ms=8)
    ax.text(J[i][0] + 0.15, J[i][1] + 0.15, f"J{i}", fontsize=9)
ax.text(5, 4.9, "surface resistances (orange) and space resistances (blue); net heat Q_i flows from E_b,i to J_i",
        ha="center", fontsize=8.5)
ax.set_xlim(-0.5, 10.5)
ax.set_ylim(-0.4, 5.2)
save(fig, "fig_S2_04_2_radiosity")
