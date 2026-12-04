"""Fig 2.5 -- dispenser and CubeSat interface, schematic side view (not to scale; EXOpod Nova features named in the manual)."""
from matplotlib.patches import FancyArrowPatch, Rectangle
from _style import C, plt, save

fig, ax = plt.subplots(figsize=(7.2, 3.4))
ax.add_patch(Rectangle((0, 0), 10, 3, fill=False, ec="#333333", lw=1.4))          # dispenser box
ax.add_patch(Rectangle((0.2, 0.4), 0.15, 2.2, fc="#bbbbbb", ec="#333333"))         # pusher plate
for x in (0.45, 0.65, 0.85):
    ax.plot([0.35, 1.05], [1.5 + (x - 0.65), 1.5 + (x - 0.65)], color="#999999", lw=0)
ax.plot([0.35, 0.55, 0.75, 0.95, 1.15], [1.5, 1.9, 1.1, 1.9, 1.5], color="#666666", lw=1.2)  # spring
ax.add_patch(Rectangle((1.2, 0.55), 7.6, 1.9, fc="#dfe7f0", ec=C[0], lw=1.2))      # CubeSat body
for y in (0.45, 2.35):
    ax.add_patch(Rectangle((1.15, y), 7.7, 0.2, fc="#9aa7b4", ec="#333333", lw=0.6))  # rails
    ax.add_patch(Rectangle((1.0, y - 0.12), 8.0, 0.08 if y < 1 else 0.08, fc="#666666", ec="none"))
ax.add_patch(Rectangle((9.75, 0.1), 0.15, 2.8, fc="#bbbbbb", ec="#333333"))       # door
ax.text(9.95, 1.5, "Door", rotation=90, va="center", fontsize=8)
ax.text(0.27, 2.75, "Pusher plate\nand spring", fontsize=7.5)
ax.text(5.0, 1.5, "EOSAT-1 (6UXL rails, 365.9 mm)", ha="center", fontsize=8.5, color=C[0])
for x in (2.5, 7.5):
    ax.add_patch(FancyArrowPatch((x, 3.6), (x, 2.62), arrowstyle="-|>", mutation_scale=10, color=C[1]))
    ax.add_patch(FancyArrowPatch((x, -0.6), (x, 0.38), arrowstyle="-|>", mutation_scale=10, color=C[1]))
ax.text(2.6, 3.35, "rail clamping force 1431-4365 N (6U)", fontsize=7.5, color=C[1])
ax.annotate("Rail ends bear on door\n(axial load, deployment axis)", (9.7, 0.55), (6.6, -0.75), fontsize=7.5,
            arrowprops=dict(arrowstyle="-", lw=0.6))
ax.annotate("Guide rails (lateral load)", (1.5, 0.37), (1.3, -0.75), fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.6))
ax.add_patch(FancyArrowPatch((10.3, 1.5), (11.4, 1.5), arrowstyle="-|>", mutation_scale=12, color="#333333"))
ax.text(10.3, 1.7, "ejection", fontsize=7.5)
ax.set_xlim(-0.3, 11.8); ax.set_ylim(-1.0, 3.9); ax.axis("off"); ax.set_aspect("equal")
save(fig, "fig_s1_02_5_dispenser")
