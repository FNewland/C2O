#!/usr/bin/env python3
"""Figure 3.2 -- telescope forms (sketches) and the obscuration of an on-axis
Cassegrain with EOSAT-1's f and D versus field (analysis/ch03_first_order.json)."""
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
from matplotlib.patches import Arc, Ellipse  # noqa: E402

c = json.load(open(VOL / "analysis" / "ch03_first_order.json"))["cassegrain"]
fig = plt.figure(figsize=(10.5, 6.3))
gs = fig.add_gridspec(2, 3, height_ratios=[1, 1.15])
titles = ["Refractive (multi-element lens)", "On-axis two-mirror (Cassegrain)", "Off-axis three-mirror anastigmat"]
for k in range(3):
    ax = fig.add_subplot(gs[0, k])
    ax.set_axis_off()
    ax.set_xlim(0, 10)
    ax.set_ylim(-3, 3)
    ax.set_title(titles[k], fontsize=9.5)
    if k == 0:
        for x in (1.5, 2.3, 4.2, 5.0, 6.2, 7.0):
            ax.add_patch(Ellipse((x, 0), 0.45, 3.4, facecolor=cp.COLORS["band"], edgecolor=cp.COLORS["accent"]))
        ax.plot([3.4, 3.4], [1.1, 1.8], color="k", lw=2)
        ax.plot([3.4, 3.4], [-1.1, -1.8], color="k", lw=2)
        for y in (1.2, -1.2):
            ax.plot([0, 1.5, 7.0, 9.2], [y, y, y * 0.7, 0], color=cp.COLORS["accent_2"], lw=0.8)
        ax.plot([9.2, 9.2], [-1.6, 1.6], color=cp.COLORS["accent_3"], lw=3)
    elif k == 1:
        ax.add_patch(Arc((10.5, 0), 6, 7, theta1=145, theta2=215, color=cp.COLORS["accent"], lw=2))
        ax.plot([3.6, 3.6], [-0.9, 0.9], color=cp.COLORS["accent"], lw=3)
        for y in (2.0, -2.0):
            ax.plot([0, 7.7], [y, y], color=cp.COLORS["accent_2"], lw=0.8)
            ax.plot([7.7, 3.6], [y, y * 0.42], color=cp.COLORS["accent_2"], lw=0.8)
            ax.plot([3.6, 9.2], [y * 0.42, 0], color=cp.COLORS["accent_2"], lw=0.8)
        ax.plot([9.2, 9.2], [-0.5, 0.5], color=cp.COLORS["accent_3"], lw=3)
        ax.text(2.0, -2.8, "secondary shadows the centre", fontsize=7.5)
    else:
        ax.add_patch(Arc((9, 1.5), 5, 5, theta1=150, theta2=200, color=cp.COLORS["accent"], lw=2))
        ax.add_patch(Arc((3, -1.0), 3, 3, theta1=-30, theta2=30, color=cp.COLORS["accent"], lw=2))
        ax.add_patch(Arc((8.5, -1.5), 4, 4, theta1=160, theta2=200, color=cp.COLORS["accent"], lw=2))
        ax.plot([0, 6.6, 4.3, 6.5, 2.0], [2.2, 2.2, -1.0, -1.6, -2.6], color=cp.COLORS["accent_2"], lw=0.8)
        ax.plot([1.7, 2.3], [-2.4, -2.8], color=cp.COLORS["accent_3"], lw=3)
        ax.text(0.2, 2.6, "no obscuration; large off-axis volume", fontsize=7.5)
ax = fig.add_subplot(gs[1, :])
curve = np.array(c["curve"])
ax.plot(curve[:, 0], curve[:, 1], color=cp.COLORS["accent"])
ax.axvline(29.856, color=cp.COLORS["accent_2"], ls="--", lw=1)
ax.text(29.4, 0.45, "EOSAT-1 field\n29.856°", ha="right", fontsize=8.5, color=cp.COLORS["accent_2"])
ax.axhline(c["image_over_aperture"], color=cp.COLORS["grey"], ls=":", lw=1)
ax.text(1, c["image_over_aperture"] + 0.03, f"detector line / aperture = {c['image_over_aperture']:.2f}: the focal plane is wider than the beam", fontsize=8)
ax.set_xlabel("Full field of view (deg)")
ax.set_ylabel("Secondary diameter / aperture")
ax.set_ylim(0.3, 1.65)
ax.set_title("On-axis Cassegrain, f = 84.5 mm, D = 30.2 mm, F/1 primary: linear obscuration ratio", fontsize=9.5)
fig.tight_layout()
cp.save(fig, "fig_P1_03_2_telescope_forms", VOL / "figures" / "out")
