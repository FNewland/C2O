#!/usr/bin/env python3
"""Figure 13.1: features inspected on a surface-mount chip joint and a through-hole joint
(schematic drawn from first principles; no figure copied from any standard)."""
from _d4style import plt, COLORS, save
from matplotlib.patches import Polygon, Rectangle

fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.6))
# --- chip component on pads
ax = axs[0]
ax.add_patch(Rectangle((0, 0), 10, 0.6, color=COLORS["grey_light"]))          # PCB
ax.add_patch(Rectangle((1.0, 0.6), 2.4, 0.15, color=COLORS["accent_5"]))      # pad L
ax.add_patch(Rectangle((6.6, 0.6), 2.4, 0.15, color=COLORS["accent_5"]))      # pad R
ax.add_patch(Rectangle((2.6, 0.85), 4.8, 1.6, color=COLORS["grey"]))          # body
ax.add_patch(Rectangle((2.6, 0.85), 0.5, 1.6, color=COLORS["ink"]))           # termination L
ax.add_patch(Rectangle((6.9, 0.85), 0.5, 1.6, color=COLORS["ink"]))           # termination R
for x0, s in ((2.6, -1), (7.4, 1)):
    ax.add_patch(Polygon([(x0, 0.75), (x0 + s * 1.5, 0.75), (x0, 1.9)], closed=True,
                         color=COLORS["accent"], alpha=0.75))
ax.annotate("fillet height\n(wets termination)", xy=(2.45, 1.6), xytext=(-0.1, 3.3),
            arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=8)
ax.annotate("toe and wetting angle\n(concave, low angle)", xy=(1.3, 0.85), xytext=(0.1, -1.2),
            arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=8)
ax.annotate("body clear of pad;\nno solder on top face", xy=(5.0, 2.45), xytext=(5.4, 3.3),
            arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=8)
ax.annotate("side overhang\nwithin pad", xy=(8.6, 0.75), xytext=(7.3, -1.2),
            arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=8)
ax.set_xlim(-0.2, 10.2); ax.set_ylim(-1.5, 4.2); ax.axis("off")
ax.set_title("Surface-mount chip joint")
# --- through-hole joint (cross-section)
ax = axs[1]
ax.add_patch(Rectangle((0, 1.0), 10, 1.0, color=COLORS["grey_light"]))         # board
ax.add_patch(Rectangle((4.2, 1.0), 0.25, 1.0, color=COLORS["accent_5"]))       # barrel L
ax.add_patch(Rectangle((5.55, 1.0), 0.25, 1.0, color=COLORS["accent_5"]))      # barrel R
ax.add_patch(Rectangle((4.75, -0.2), 0.5, 3.6, color=COLORS["ink"]))           # lead
ax.add_patch(Polygon([(4.45, 1.0), (4.75, 1.0), (4.75, 2.0), (4.45, 2.0)], color=COLORS["accent"], alpha=0.75))
ax.add_patch(Polygon([(5.25, 1.0), (5.55, 1.0), (5.55, 2.0), (5.25, 2.0)], color=COLORS["accent"], alpha=0.75))
ax.add_patch(Polygon([(3.4, 2.0), (4.75, 2.0), (4.75, 2.9)], color=COLORS["accent"], alpha=0.75))
ax.add_patch(Polygon([(6.6, 2.0), (5.25, 2.0), (5.25, 2.9)], color=COLORS["accent"], alpha=0.75))
ax.add_patch(Polygon([(3.9, 1.0), (4.75, 1.0), (4.75, 0.4)], color=COLORS["accent"], alpha=0.75))
ax.add_patch(Polygon([(6.1, 1.0), (5.25, 1.0), (5.25, 0.4)], color=COLORS["accent"], alpha=0.75))
ax.annotate("solder side fillet:\nlead outline visible", xy=(6.0, 2.3), xytext=(6.6, 3.4),
            arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=8)
ax.annotate("barrel fill\n(vertical fill of the hole)", xy=(5.65, 1.5), xytext=(7.0, 1.3),
            arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=8)
ax.annotate("component side wetting", xy=(4.3, 0.75), xytext=(0.2, -0.6),
            arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=8)
ax.annotate("lead protrusion\nwithin limits", xy=(4.9, 3.3), xytext=(1.2, 3.4),
            arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=8)
ax.set_xlim(-0.2, 10.2); ax.set_ylim(-1.0, 4.2); ax.axis("off")
ax.set_title("Plated through-hole joint")
save(fig, "fig_d4_13_1_joints")
