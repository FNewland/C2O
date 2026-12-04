#!/usr/bin/env python3
"""Figure 2.1 -- framing, pushbroom and whiskbroom acquisition (schematic)."""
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
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.9))
titles = ["Framing (step and stare)", "Pushbroom", "Whiskbroom (scanner)"]
for ax, t in zip(axs, titles):
    ax.set_axis_off()
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-0.3, 3.2)
    ax.set_title(t, fontsize=10.5)
    ax.add_patch(Rectangle((-0.18, 2.55), 0.36, 0.3, facecolor=cp.COLORS["grey"], edgecolor="none"))
    ax.annotate("", xy=(0.0, 3.15), xytext=(0.0, 2.88), arrowprops=dict(arrowstyle="-|>", color=cp.COLORS["ink"]))
    ax.text(0.08, 3.05, "v", fontsize=9, style="italic")
# ground plane as a parallelogram with flight direction "up the page"
def ground(ax):
    ax.add_patch(Polygon([[-1.5, -0.2], [1.5, -0.2], [1.2, 1.2], [-1.2, 1.2]], closed=True,
                         facecolor=cp.COLORS["band"], edgecolor=cp.COLORS["grey_light"]))
for ax in axs:
    ground(ax)
# framing: footprints of successive frames
ax = axs[0]
for k, a in enumerate((0.25, 0.45, 1.0)):
    y0 = -0.1 + 0.42 * k
    ax.add_patch(Polygon([[-0.8, y0], [0.8, y0], [0.72, y0 + 0.38], [-0.72, y0 + 0.38]], closed=True,
                         facecolor=cp.COLORS["accent"], alpha=a * 0.6, edgecolor=cp.COLORS["accent"]))
ax.plot([-0.18, -0.72, 0.72, 0.18], [2.55, 0.76, 0.76, 2.55], color=cp.COLORS["accent"], lw=0.8)
ax.text(0, -0.28, "2-D array, one exposure per frame", ha="center", fontsize=8.5)
# pushbroom: one line across the swath, swept by motion
ax = axs[1]
ax.add_patch(Polygon([[-1.15, 0.05], [1.15, 0.05], [1.1, 0.85], [-1.1, 0.85]], closed=True,
                     facecolor=cp.COLORS["accent"], alpha=0.18, edgecolor="none"))
ax.plot([-1.1, 1.1], [0.85, 0.85], color=cp.COLORS["accent_2"], lw=3)
ax.plot([-0.18, -1.1, 1.1, 0.18], [2.55, 0.85, 0.85, 2.55], color=cp.COLORS["accent_2"], lw=0.8)
ax.text(0, -0.28, "linear array across track; motion builds lines", ha="center", fontsize=8.5)
# whiskbroom: small detector swept across track by a mirror
ax = axs[2]
xs = np.linspace(-1.1, 1.1, 9)
for k, y in enumerate(np.linspace(0.1, 0.85, 5)):
    ax.plot([-1.1 + 0.04 * k, 1.1 - 0.04 * k], [y, y + 0.06], color=cp.COLORS["accent"], lw=1, alpha=0.6)
ax.add_patch(Rectangle((0.35, 0.82), 0.12, 0.1, facecolor=cp.COLORS["accent_2"]))
ax.plot([0.0, 0.41], [2.55, 0.9], color=cp.COLORS["accent_2"], lw=0.9)
ax.annotate("", xy=(1.0, 0.98), xytext=(-1.0, 0.98), arrowprops=dict(arrowstyle="<->", color=cp.COLORS["ink"], lw=0.8))
ax.text(0, -0.28, "few detectors; scan mirror sweeps across track", ha="center", fontsize=8.5)
cp.save(fig, "fig_P1_02_1_acquisition_modes", VOL / "figures" / "out")
