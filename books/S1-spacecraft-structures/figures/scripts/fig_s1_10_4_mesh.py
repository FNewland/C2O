"""Fig 10.4 -- the EOSAT-1 shell mesh (nx = 10), with unit centroids, from the cached mesh of
ch10_eosat1_fe (analysis/out/ch10_eosat1_mesh.npz)."""
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from _style import ANA, C, plt, save

d = np.load(ANA / "ch10_eosat1_mesh.npz")
ids, xyz, quads = d["ids"], d["xyz"] * 1e3, d["quads"]
idx = {int(n): i for i, n in enumerate(ids)}
polys = [[xyz[idx[int(n)]] for n in q] for q in quads]
fig = plt.figure(figsize=(5.6, 6.0))
ax = fig.add_subplot(111, projection="3d")
pc = Poly3DCollection(polys, facecolor="#dfe7f0", edgecolor="#5a6b7d", linewidths=0.25, alpha=0.35)
ax.add_collection3d(pc)
for r in d["refs"]:
    ax.scatter(r[1] * 1e3, r[2] * 1e3, r[3] * 1e3, color=C[1], s=18, depthshade=False)
ax.set_xlim(-60, 60); ax.set_ylim(-120, 120); ax.set_zlim(-190, 190)
ax.set_box_aspect((120, 240, 380))
ax.set_xlabel("X (mm)"); ax.set_ylabel("Y (mm)"); ax.set_zlabel("Z (mm)")
ax.view_init(elev=18, azim=-58)
ax.grid(False)
for a in (ax.xaxis, ax.yaxis, ax.zaxis):
    a.pane.set_facecolor("white"); a.pane.set_edgecolor("#cccccc")
save(fig, "fig_s1_10_4_mesh")
