#!/usr/bin/env python3
"""Fig 5.4 -- rail boundary conditions of EOSAT-1 in the dispenser and the beam idealisations (schematic)."""
import matplotlib.patches as P
from _style_ch05_08 import plt, C, save

fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.4), gridspec_kw=dict(width_ratios=[1.25, 1]))
ax = axs[0]
ax.add_patch(P.Rectangle((-0.5, -1.4), 21, 2.8, fc="#f2f2f2", ec=C["grey"]))       # dispenser
ax.add_patch(P.Rectangle((1.5, -1.0), 18.3, 2.0, fc="#cfe3f2", ec=C["blue"]))       # spacecraft
for y in (-1.0, 0.85):
    ax.add_patch(P.Rectangle((1.5, y), 18.3, 0.15, fc=C["blue"], ec=C["blue"]))     # rails
ax.add_patch(P.Rectangle((0.6, -1.2), 0.9, 2.4, fc=C["orange"], ec=C["orange"]))    # pusher plate
ax.add_patch(P.Rectangle((19.8, -1.2), 0.5, 2.4, fc=C["grey"], ec=C["grey"]))       # door
for x in (4, 10.6, 17):
    ax.annotate("", xy=(x, 1.0), xytext=(x, 1.8), arrowprops=dict(arrowstyle="-|>", color=C["red"]))
    ax.annotate("", xy=(x, -1.0), xytext=(x, -1.8), arrowprops=dict(arrowstyle="-|>", color=C["red"]))
ax.text(10.6, 2.1, "rail clamping (lateral)", ha="center", fontsize=7.5, color=C["red"])
ax.text(1.0, -2.3, "pusher plate\n(-Z rail ends)", ha="center", fontsize=7.5)
ax.text(20.0, -2.3, "door\n(+Z rail ends)", ha="center", fontsize=7.5)
ax.text(10.6, 0, "EOSAT-1, 366 mm", ha="center", va="center", fontsize=8)
ax.set_xlim(-1, 22); ax.set_ylim(-3, 2.6); ax.axis("off")
ax.set_title("Supports in the dispenser", fontsize=9)
ax = axs[1]
for row, (lab, fix) in enumerate((("fixed at rail ends (upper bound)", True), ("pinned at rail ends (lower bound)", False))):
    y = 1.6 - row * 2.0
    ax.plot([0, 10], [y, y], color=C["blue"], lw=3)
    for x in (0, 10):
        if fix:
            ax.add_patch(P.Rectangle((x - (0.4 if x == 0 else 0), y - 0.6), 0.4, 1.2, fc="none", ec=C["black"], hatch="////"))
        else:
            ax.add_patch(P.Polygon([(x, y), (x - 0.4, y - 0.6), (x + 0.4, y - 0.6)], fc="none", ec=C["black"]))
    ax.text(5, y + 0.45, lab, ha="center", fontsize=7.5)
ax.text(5, -1.6, "Distributed mass 12.40 kg; EI from the rails,\nGA from the two walls parallel to the load", ha="center", fontsize=7.5)
ax.set_xlim(-1, 11); ax.set_ylim(-2.3, 2.6); ax.axis("off")
ax.set_title("Beam idealisations used in WE 5.4", fontsize=9)
save(fig, "fig_s1_05_4_rail_bc")
