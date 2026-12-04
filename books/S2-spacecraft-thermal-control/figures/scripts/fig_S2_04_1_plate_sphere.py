#!/usr/bin/env python3
"""Figure 4.1: geometry of the plate-to-sphere view factor (schematic, to scale for 513 km).

Output: figures/out/fig_S2_04_1_plate_sphere.png. CC BY 4.0.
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
from matplotlib.patches import Circle, Arc  # noqa: E402
R, h = 6371.0, 513.0
rho = np.arcsin(R / (R + h))
fig, ax = plt.subplots(figsize=(6.5, 6))
ax.add_patch(Circle((0, 0), R, facecolor=COLORS["band"], edgecolor=COLORS["accent"], lw=1.2))
S = np.array([0, R + h])
for sgn in (-1, 1):
    tx = R * np.sin(np.pi / 2 - rho) * sgn
    ty = R * np.cos(np.pi / 2 - rho)
    tang = np.array([R * np.cos(np.pi/2 - (np.pi/2 - rho)) * 0, 0])
for sgn in (-1, 1):
    # tangent point: angle from vertical at Earth's centre = pi/2 - rho
    phi = np.pi / 2 - rho
    tp = np.array([sgn * R * np.sin(phi), R * np.cos(phi)])
    ax.plot([S[0], tp[0]], [S[1], tp[1]], color=COLORS["grey"], lw=1, ls="--")
ax.plot(*S, "o", color=COLORS["ink"])
# plate tilted 60 deg from nadir
th = np.radians(60)
n = np.array([np.sin(th), -np.cos(th)])
t = np.array([n[1], -n[0]])
L = 250
ax.plot([S[0] - t[0] * L, S[0] + t[0] * L], [S[1] - t[1] * L, S[1] + t[1] * L], color=COLORS["accent_2"], lw=3)
ax.annotate("", S + 900 * n, S, arrowprops=dict(arrowstyle="->", color=COLORS["accent_2"], lw=1.5))
ax.text(S[0] + 950 * n[0], S[1] + 950 * n[1] - 250, "plate normal n", fontsize=9, color=COLORS["accent_2"])
ax.annotate("", (0, R), S, arrowprops=dict(arrowstyle="->", color=COLORS["ink"], lw=1))
ax.text(150, R + 150, "nadir", fontsize=9)
ax.add_patch(Arc(S, 1400, 1400, theta1=-90, theta2=-90 + 60, color=COLORS["ink"]))
ax.text(S[0] + 250, S[1] - 900, "θ", fontsize=12)
ax.text(-4300, R + h + 350, f"ρ = arcsin(R/(R+h)) = {np.degrees(rho):.2f}°\n(Earth's angular radius at 513 km)", fontsize=9)
ax.text(-1200, 5200, "Earth, R = 6371 km (drawn to scale)", fontsize=10, color=COLORS["accent"])
ax.set_xlim(-4500, 4500)
ax.set_ylim(4600, 7900)
ax.set_aspect("equal")
ax.axis("off")
save(fig, "fig_S2_04_1_plate_sphere")
