#!/usr/bin/env python3
"""Fig. 12.3 -- Alignment chain from the reference cube to the star trackers and the imager boresight
(schematic; positions from geometry.yaml) with the budget terms of Table 12.5."""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle, Polygon
try:
    from c2o_core.plotting import apply_style, COLORS
    apply_style()
except Exception:
    COLORS = {"ink": "#1f1f1f", "accent": "#1f4e79", "accent_2": "#c55a11", "accent_3": "#2e7d32", "accent_4": "#6a1b9a", "grey": "#6e6e6e", "grey_light": "#bdbdbd", "band": "#e8eef5"}

import yaml
OUT = HERE.parent / "out" / "fig_v1_12_3_alignment.png"
g = yaml.safe_load(open(HERE.parents[3] / "sim/configs/eosat1/geometry.yaml"))
fig, ax = plt.subplots(figsize=(7.6, 4.6)); ax.grid(False)
bx, by, bz = g["bus"]["size_m"]
ax.add_patch(Rectangle((-by / 2, -bz / 2), by, bz, fc=COLORS["band"], ec=COLORS["accent"]))
ax.text(-0.155, -0.235, "EOSAT-1 body, Y–Z plane", ha="left", fontsize=8, color=COLORS["accent"])
for st in g["star_trackers"]:
    x, y, z = st["position_m"]; b = st["boresight"]
    ax.add_patch(Rectangle((y - 0.015, z - 0.025), 0.03, 0.025, fc=COLORS["accent_3"], ec=COLORS["ink"]))
    ax.add_patch(FancyArrowPatch((y, z), (y + 0.09 * b[1], z + 0.09 * b[2]), arrowstyle="-|>", mutation_scale=10, color=COLORS["accent_3"]))
    ax.text(y + 0.10 * b[1] + 0.005, z + 0.10 * b[2], st["id"].upper(), fontsize=8, color=COLORS["accent_3"])
px, py, pz = g["payload"]["position_m"]
ax.add_patch(Rectangle((py - 0.03, pz), 0.06, 0.05, fc=COLORS["accent_2"], ec=COLORS["ink"]))
ax.add_patch(FancyArrowPatch((py, pz), (py, pz - 0.09), arrowstyle="-|>", mutation_scale=10, color=COLORS["accent_2"]))
ax.text(py + 0.012, pz - 0.07, "imager boresight (−Z)", fontsize=8, color=COLORS["accent_2"])
cubes = {"C0 reference cube\n(on structure)": (-0.09, 0.0), "C1 ST cube": (0.0, 0.13), "C2 imager cube": (0.045, -0.15)}
for lab, (y, z) in cubes.items():
    ax.add_patch(Rectangle((y - 0.008, z - 0.008), 0.016, 0.016, fc="white", ec=COLORS["ink"], lw=1.2))
    ax.text(y + 0.014, z - 0.004, lab, fontsize=7.5)
ax.plot([-0.09, 0.0], [0.0, 0.13], color=COLORS["grey"], ls="--", lw=1)
ax.plot([-0.09, 0.045], [0.0, -0.15], color=COLORS["grey"], ls="--", lw=1)
ax.text(0.14, 0.05, "Chain (Table 12.5):\ntheodolite on C1 and C0: 7.1″\nST cube to ST frame: 10″\nimager cube to boresight: 10″\nlaunch + thermal shift: 15″\nRSS 21.8″ (1.6 GSD)", fontsize=7.5, va="center")
ax.set_xlim(-0.16, 0.30); ax.set_ylim(-0.30, 0.30); ax.set_aspect("equal")
ax.set_xlabel("body Y (m)"); ax.set_ylabel("body Z (m)")
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
