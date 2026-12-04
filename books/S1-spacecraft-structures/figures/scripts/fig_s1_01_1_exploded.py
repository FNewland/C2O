"""Fig 1.1 -- EOSAT-1 structural schematic, wing stacks exploded along X (layout E-10, geometry.yaml;
wing stacks drawn on the +-X faces where the 209 mm panels fit, see S1-DR finding in Ch. 1).
Unit box sizes are schematic [ASSUMPTION]; centroids follow E-10."""
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from _style import C, plt, save


def box(ax, c, s, color, alpha=0.55, lw=0.4):
    x, y, z = c; dx, dy, dz = (v / 2 for v in s)
    v = np.array([[x - dx, y - dy, z - dz], [x + dx, y - dy, z - dz], [x + dx, y + dy, z - dz], [x - dx, y + dy, z - dz],
                  [x - dx, y - dy, z + dz], [x + dx, y - dy, z + dz], [x + dx, y + dy, z + dz], [x - dx, y + dy, z + dz]])
    f = [[v[i] for i in q] for q in ([0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 3, 7, 4])]
    ax.add_collection3d(Poly3DCollection(f, facecolor=color, edgecolor="#222222", linewidths=lw, alpha=alpha))


fig = plt.figure(figsize=(7.2, 5.0))
ax = fig.add_subplot(111, projection="3d")
X, Y, Z = 0.100, 0.226, 0.366
# frame: four rails along Z at the corners (8.5 mm square) and end rings
r = 0.0085
for sx in (-1, 1):
    for sy in (-1, 1):
        box(ax, (sx * (X / 2 - r / 2), sy * (Y / 2 - r / 2), 0), (r, r, Z), "#9aa7b4", 0.9)
for zz in (-Z / 2 + 0.004, Z / 2 - 0.004, -0.183 + 0.176):
    box(ax, (0, 0, zz), (X - 2 * r, Y - 2 * r, 0.003), "#c9d3dd", 0.35)
units = [("Imager", (0, 0, -0.095), (0.098, 0.098, 0.176), C[0]),
         ("Propulsion", (0, 0, 0.052), (0.09, 0.098, 0.095), C[1]),
         ("Battery", (0, -0.075, -0.090), (0.085, 0.05, 0.09), C[2]),
         ("OBC", (0, 0.075, -0.090), (0.085, 0.05, 0.09), C[4]),
         ("AOCS", (0, -0.075, 0.100), (0.085, 0.05, 0.11), C[3]),
         ("TT&C", (0, 0.075, 0.100), (0.085, 0.05, 0.08), C[5])]
for n, c, s, col in units:
    box(ax, c, s, col, 0.6)
from matplotlib.patches import Patch
hand = [Patch(fc=col, ec="#222222", alpha=0.6, label=f"{n}  z = {1000*c[2]:+.0f} mm, y = {1000*c[1]:+.0f} mm") for n, c, s_, col in units]
hand += [Patch(fc="#9aa7b4", label="Rails (8.5 mm square) and decks"), Patch(fc="#d9b44a", alpha=0.5, label="Wing stacks, 10 mm (ENDUROSAT-6UDSA)")]
fig.legend(handles=hand, loc="center left", bbox_to_anchor=(0.80, 0.5), fontsize=7)
for sx in (-1, 1):   # wings stowed against the +-X faces (209 mm wide panels), exploded 0.10 m outward
    box(ax, (sx * (X / 2 + 0.005 + 0.10), 0, 0), (0.010, 0.209, 0.342), "#d9b44a", 0.40)
    ax.text(sx * (X / 2 + 0.11), 0, 0.20, "Wing stack\n(stowed, exploded)", fontsize=7, ha="center")
ax.quiver(0, 0, -0.26, 0, 0, 0.08, color="k", lw=0.8); ax.text(0, 0, -0.29, "+Z (deployment axis)", fontsize=7)
ax.set_xlim(-0.2, 0.2); ax.set_ylim(-0.25, 0.25); ax.set_zlim(-0.3, 0.25)
ax.set_box_aspect((0.4, 0.52, 0.55))
ax.set_xticks([-0.1, 0, 0.1]); ax.set_yticks([-0.2, 0, 0.2]); ax.set_zticks([-0.2, 0, 0.2])
ax.set_xlabel("X (m)"); ax.set_ylabel("Y (m)"); ax.set_zlabel("Z (m)")
ax.view_init(elev=18, azim=-58)
ax.xaxis.pane.fill = ax.yaxis.pane.fill = ax.zaxis.pane.fill = False
save(fig, "fig_s1_01_1_exploded")
