#!/usr/bin/env python3
"""Figure 2.2 -- spherical-Earth swath geometry with the EOSAT-1 numbers.

Angles exaggerated for legibility; labelled values from analysis/ch02_geometry.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as cp  # noqa: E402
cp.apply_style()
import matplotlib.pyplot as plt  # noqa: E402

g = json.load(open(VOL / "analysis" / "ch02_geometry.json"))["WE2_1"]["513"]
fig, ax = plt.subplots(figsize=(7.5, 5.6))
ax.set_axis_off()
ax.set_aspect("equal")
Re, h = 1.0, 0.55                       # drawing units (exaggerated altitude)
eta = math.radians(32)                  # exaggerated half-angle for the drawing
r = Re + h
eps_int = math.pi - math.asin(r / Re * math.sin(eta))
lam = math.pi - eta - eps_int
th = np.linspace(-0.9, 0.9, 300)
ax.plot(Re * np.sin(th), Re * np.cos(th), color=cp.COLORS["accent"], lw=1.5)
S = np.array([0, r])
T = np.array([Re * math.sin(lam), Re * math.cos(lam)])
T2 = np.array([-Re * math.sin(lam), Re * math.cos(lam)])
O = np.array([0, 0.25])
ax.plot(*zip(S, T), color=cp.COLORS["accent_2"], lw=1.2)
ax.plot(*zip(S, T2), color=cp.COLORS["accent_2"], lw=1.2)
ax.plot(*zip(S, [0, Re]), color=cp.COLORS["grey"], lw=1, ls="--")
ax.plot([0, T[0]], [-0.0, T[1]], color=cp.COLORS["grey"], lw=0.8, ls=":")
ax.plot([0, 0], [0.0, Re], color=cp.COLORS["grey"], lw=0.8, ls=":")
ax.text(0.02, -0.06, "Earth centre (not to scale)", fontsize=7.5, color=cp.COLORS["grey"])
ax.scatter(*S, color=cp.COLORS["ink"], zorder=4)
ax.text(S[0] + 0.04, S[1], "EOSAT-1", fontsize=9, va="center")
ax.text(0.03, r - 0.25, r"$\eta$", fontsize=11)
ax.text(T[0] + 0.03, T[1] + 0.03, r"target, elevation $\varepsilon$", fontsize=9)
ax.text(0.06, 0.62, r"$\lambda$ (Earth central angle)", fontsize=9)
ax.text(0.5 * (S[0] + T[0]) + 0.05, 0.5 * (S[1] + T[1]), r"slant range $D$", fontsize=9, color=cp.COLORS["accent_2"])
ax.text(-0.02, (Re + r) / 2, r"$h$", fontsize=10, ha="right")
box = (f"At 513 km (EOSAT-1):\n"
       f"half-FOV $\\eta$ = 14.928°\n"
       f"view zenith at edge = {g['edge_view_zenith_deg']:.2f}°\n"
       f"slant range at edge = {g['edge_range']:.1f} km\n"
       f"swath: flat {g['swath_flat']:.1f} km, spherical {g['swath_sph']:.1f} km\n"
       f"GSD: nadir {g['gsd']:.2f} m; edge {g['edge_gsd_cross']:.1f} m across, {g['edge_gsd_along']:.1f} m along")
ax.text(-1.05, -0.55, box, fontsize=8.6, va="bottom",
        bbox=dict(boxstyle="round", facecolor=cp.COLORS["band"], edgecolor=cp.COLORS["grey_light"]))
ax.text(0.55, 1.62, "Angles exaggerated for clarity", fontsize=7.5, color=cp.COLORS["grey"])
ax.set_xlim(-1.1, 1.1)
ax.set_ylim(-0.6, 1.7)
cp.save(fig, "fig_P1_02_2_swath_geometry", VOL / "figures" / "out")
