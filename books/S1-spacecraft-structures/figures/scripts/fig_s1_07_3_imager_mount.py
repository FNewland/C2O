#!/usr/bin/env python3
"""Fig 7.3 -- imager mount geometry and bolt pattern (schematic, E-13)."""
import matplotlib.patches as P
from _style_ch05_08 import plt, C, save

fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.8))
ax = axs[0]  # plan view on the deck
ax.add_patch(P.Rectangle((-105, -46), 210, 92, fc="#eeeeee", ec=C["grey"]))
ax.add_patch(P.Rectangle((-49, -49), 98.3, 98.3, fc="none", ec=C["blue"], ls="--"))
for sx in (-1, 1):
    for sy in (-1, 1):
        ax.add_patch(P.Circle((sx * 35, sy * 35), 3.0, fc=C["orange"], ec=C["black"]))
ax.add_patch(P.Circle((0, 0), 30, fc="white", ec=C["blue"]))
ax.text(0, 0, "aperture", ha="center", va="center", fontsize=7.5)
ax.annotate("", xy=(-35, -60), xytext=(35, -60), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(0, -67, "70 mm", ha="center", fontsize=7.5)
ax.text(-103, 50, "-Z deck clear span 210 x 92 mm (edges supported)", fontsize=7.5)
ax.text(52, 40, "imager\nenvelope", fontsize=7.5, color=C["blue"])
ax.set_xlim(-115, 115); ax.set_ylim(-75, 62); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Plan on the -Z deck (body Y across, X up)", fontsize=9)
ax = axs[1]  # side view
ax.add_patch(P.Rectangle((-60, -6), 120, 6, fc="#eeeeee", ec=C["grey"]))
ax.add_patch(P.Rectangle((-49, 4), 98.3, 176, fc="#cfe3f2", ec=C["blue"]))
ax.add_patch(P.Rectangle((-55, 0), 110, 4, fc=C["grey"], ec=C["black"]))
for x in (-35, 35):
    ax.plot([x, x], [-6, 4], color=C["orange"], lw=3)
ax.plot(0, 4 + 88, "+", color=C["red"], ms=10); ax.text(4, 96, "CG, 88 mm above\nthe interface", fontsize=7.5, color=C["red"])
ax.annotate("", xy=(30, 92), xytext=(-20, 92), arrowprops=dict(arrowstyle="<-", color=C["red"]))
ax.text(-48, 100, "3$\\sigma$ load\n444 N", fontsize=7.5, color=C["red"])
ax.text(0, -16, "bracket foot 4 mm on the deck; M3 A286 into helical-coil inserts", ha="center", fontsize=7.5)
ax.set_xlim(-70, 70); ax.set_ylim(-22, 190); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Side view", fontsize=9)
save(fig, "fig_s1_07_3_imager_mount")
