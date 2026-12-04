#!/usr/bin/env python3
"""Fig 1.1: AOCS functional block diagram with the EOSAT-1 units (aocs.yaml, geometry.yaml)."""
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

from matplotlib.patches import FancyBboxPatch


def box(ax, x, y, w, h, title, lines, fc):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=C["ink"], lw=0.8))
    ax.text(x + w / 2, y + h - 0.16, title, ha="center", va="top", fontsize=9, weight="bold", color=C["ink"])
    for i, s in enumerate(lines):
        ax.text(x + w / 2, y + h - 0.48 - 0.25 * i, s, ha="center", va="top", fontsize=6.9, color=C["ink"])


def arrow(ax, p, q, text=None, off=(0, 0.1)):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", lw=0.9, color=C["ink"]))
    if text:
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], text, ha="center", fontsize=6.8, color=C["grey"])


fig, ax = plt.subplots(figsize=(9.4, 4.8))
ax.set_xlim(0, 13.2); ax.set_ylim(0, 7.3); ax.axis("off")
box(ax, 0.1, 2.6, 2.6, 2.6, "Sensors", ["2 star trackers (ST1 +Z,", "ST2 canted 45° to +Y)", "3 gyro axes", "1 magnetometer (boom)",
                                        "6 coarse sun heads", "GPS receiver"], C["band"])
box(ax, 3.6, 2.6, 2.5, 2.6, "Determination", ["TRIAD (sun + field)", "6-state MEKF", "(attitude error,", "gyro bias)", "knowledge 3σ out"], "#f3f3f3")
box(ax, 7.0, 2.6, 2.6, 2.6, "Control laws", ["B-dot (DETUMBLE)", "magnetic sun pointing", "quaternion PD + FF", "slew, inertial hold", "cross-product desat"], "#f3f3f3")
box(ax, 10.5, 2.6, 2.6, 2.6, "Actuators", ["4 reaction wheels,", "30° pyramid,", "30 mN m s each", "3 magnetorquer rods,", "1.6 A m² each"], C["band"])
box(ax, 5.0, 0.15, 3.4, 1.6, "Spacecraft dynamics", ["rigid body + wheel momentum", "gravity gradient, drag, SRP,", "residual dipole, thrust offset"], "white")
box(ax, 3.4, 5.75, 6.4, 1.4, "Mode manager and FDIR", ["10 modes, guards and dwell times; FDIR demotes to COARSE_SUN",
                                                         "reference generator: LVLH nadir, Sun, commanded quaternion"], "white")
arrow(ax, (2.7, 3.9), (3.6, 3.9), "meas.", off=(0, 0.15))
arrow(ax, (6.1, 3.9), (7.0, 3.9), "q̂, ω̂, b̂", off=(0, 0.15))
arrow(ax, (9.6, 3.9), (10.5, 3.9), "τ, m", off=(0, 0.15))
arrow(ax, (11.6, 2.6), (8.4, 1.0), "wheel torque, m × B", off=(0.9, -0.1))
arrow(ax, (5.0, 1.0), (1.4, 2.6), "true q, ω, B, Sun", off=(-0.9, -0.1))
arrow(ax, (8.3, 5.75), (8.3, 5.2))
arrow(ax, (4.85, 5.2), (4.85, 5.75))
save(fig, "fig_S4_01_1_aocs_blocks.png")

