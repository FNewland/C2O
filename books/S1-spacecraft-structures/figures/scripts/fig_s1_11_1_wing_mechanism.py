"""Fig 11.1 -- EOSAT-1 wing mechanism, top view looking down body -Z (schematic, to scale from
geometry.yaml): (a) the baseline wing root on the +-Y faces, deployed Z-fold, and the stowed
209 mm panel against the 100 mm wide +-Y face; (b) design-review option 1, stack stowed on the
+-X faces (226 mm wide) with the root hinge at the X-Y edge."""
import matplotlib.patches as mp
from _style import C, plt, save

X, Y, P, T = 100, 226, 209, 5          # body, panel width, panel thickness (mm, schematic)
fig, axs = plt.subplots(1, 2, figsize=(7.4, 4.4))
for ax in axs:
    ax.add_patch(mp.Rectangle((-X / 2, -Y / 2), X, Y, fc="#eeeeee", ec="#333333", lw=1.2))
    ax.text(0, 0, "body\n100 × 226", ha="center", va="center", fontsize=7.5)
    ax.set_aspect("equal")
    ax.axis("off")
# (a) baseline
ax = axs[0]
ax.set_title("(a) Baseline: root on ±Y faces", fontsize=9)
# deployed wing along +Y: two panels in line
ax.add_patch(mp.Rectangle((-T / 2, Y / 2), T, P, fc=C[0], alpha=0.35, ec=C[0]))
ax.add_patch(mp.Rectangle((-T / 2, Y / 2 + P), T, P, fc=C[0], alpha=0.35, ec=C[0]))
ax.text(8, Y / 2 + P, "deployed\n2 × 209 mm", fontsize=7, color=C[0], va="center")
# stowed panel (hypothetical) against -Y face, overhanging
ax.add_patch(mp.Rectangle((-P / 2, -Y / 2 - 2 * T), P, 2 * T, fc=C[1], alpha=0.5, ec=C[1]))
ax.annotate("", xy=(-P / 2, -Y / 2 - 30), xytext=(P / 2, -Y / 2 - 30), arrowprops=dict(arrowstyle="<->", lw=0.8, color=C[1]))
ax.text(0, -Y / 2 - 75, "stowed stack 209 mm wide\non a 100 mm face: overhangs\n54.5 mm each side", ha="center", fontsize=7, color=C[1])
ax.plot([-X / 2, -X / 2], [-Y / 2 - 15, -Y / 2 - 40], color="#333333", lw=0.5, ls=":")
ax.plot([X / 2, X / 2], [-Y / 2 - 15, -Y / 2 - 40], color="#333333", lw=0.5, ls=":")
ax.set_xlim(-160, 160)
ax.set_ylim(-250, Y / 2 + 2 * P + 10)
ax.text(-155, Y / 2 + 2 * P - 10, "+Y ↑   +X →", fontsize=7)
# (b) option 1
ax = axs[1]
ax.set_title("(b) Option 1: stowed on ±X faces", fontsize=9)
for s in (1, -1):
    # stack on +X (wing +Y) and on -X (wing -Y), hinge at the X-Y edge
    x0 = s * X / 2 if s > 0 else -X / 2 - 2 * T
    ax.add_patch(mp.Rectangle((x0, -P / 2 + s * 8.5), 2 * T, P, fc=C[1], alpha=0.5, ec=C[1]))
    hx, hy = s * (X / 2 + T), s * Y / 2
    ax.plot(hx, hy, "ko", ms=4)
ax.text(X / 2 + 14, 0, "+Y wing stack\n(209 of 226 mm)", fontsize=7, color=C[1], va="center")
ax.text(-X / 2 - 14, 0, "−Y wing stack\n(covers the\n−X thruster)", fontsize=7, color=C[1], va="center", ha="right")
ax.text(X / 2 + 8, Y / 2 + 6, "root hinge\nat X–Y edge", fontsize=7)
ax.set_xlim(-190, 190)
ax.set_ylim(-230, Y / 2 + 2 * P + 10)
save(fig, "fig_s1_11_1_wing_mechanism")
