#!/usr/bin/env python3
"""Fig 6.3 -- sandwich panel failure modes (schematic)."""
import numpy as np
import matplotlib.patches as P
from _style_ch05_08 import plt, C, save

fig, axs = plt.subplots(2, 3, figsize=(8.4, 3.8))
x = np.linspace(0, 10, 200)
def panel(ax, top=None, bot=None, core_shear=False):
    yt = 1.0 + (top if top is not None else 0 * x)
    yb = 0.0 + (bot if bot is not None else 0 * x)
    ax.fill_between(x, yb + 0.12, yt - 0.12, color="#f4e3b5", lw=0)
    ax.plot(x, yt, color=C["blue"], lw=2.2); ax.plot(x, yb, color=C["blue"], lw=2.2)
    if core_shear:
        for xi in np.arange(0.5, 10, 0.8):
            ax.plot([xi, xi + 0.5], [0.12, 0.88], color=C["orange"], lw=0.8)
    ax.set_xlim(-0.3, 10.3); ax.set_ylim(-0.8, 1.8); ax.axis("off")
panel(axs[0, 0], top=-0.15 * np.sin(np.pi * x / 10), bot=-0.15 * np.sin(np.pi * x / 10)); axs[0, 0].set_title("face yield or fracture\n(bending)", fontsize=8)
panel(axs[0, 1], core_shear=True); axs[0, 1].set_title("core shear failure", fontsize=8)
panel(axs[0, 2], top=0.12 * np.sin(2 * np.pi * x / 2.5) * (x > 3) * (x < 8)); axs[0, 2].set_title("face wrinkling", fontsize=8)
ax = axs[1, 0]; panel(ax, top=-0.05 * (np.sin(np.pi * (x % 0.8) / 0.8))); ax.set_title("intracell buckling (dimpling)", fontsize=8)
ax = axs[1, 1]; panel(ax, top=-0.35 * np.exp(-((x - 5) / 0.8) ** 2)); ax.set_title("local crushing under a point load", fontsize=8)
ax.annotate("", xy=(5, 0.7), xytext=(5, 1.6), arrowprops=dict(arrowstyle="-|>", color=C["red"]))
ax = axs[1, 2]; panel(ax)
ax.add_patch(P.Rectangle((4.4, 0.0), 1.2, 1.0, fc=C["grey"], ec=C["black"]))
ax.add_patch(P.Ellipse((5, 0.5), 2.4, 1.2, fc="none", ec=C["orange"], ls="--"))
ax.annotate("", xy=(5, 1.65), xytext=(5, 1.0), arrowprops=dict(arrowstyle="-|>", color=C["red"]))
ax.set_title("insert pull-out", fontsize=8)
save(fig, "fig_s1_06_3_sandwich_modes")
