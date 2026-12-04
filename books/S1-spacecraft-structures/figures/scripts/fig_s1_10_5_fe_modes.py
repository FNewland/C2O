"""Fig 10.5 -- three fixed-base modes of the EOSAT-1 model (BC A, rail ends, nx = 10): deformed shell
mid-surface coloured by displacement, scaled to the largest shell displacement of each mode; the
title gives the unit carrying most of the mode's kinetic energy (ch10_fe_modeshapes)."""
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from _style import ANA, analysis, plt, save

d = np.load(ANA / "ch10_eosat1_mesh.npz")
sh = analysis("ch10_fe_modeshapes")["energy_shares"]
ids, xyz, quads = d["ids"], d["xyz"] * 1e3, d["quads"]
idx = {int(n): i for i, n in enumerate(ids)}
sel = [(0, "stowed wings in phase (X)"), (6, "AOCS unit on its deck (Y)"), (12, "imager on bracket and deck (X)")]
fig = plt.figure(figsize=(7.8, 4.8))
for k, (mi, label) in enumerate(sel):
    U = d["modesA2d"][mi]
    mag = np.linalg.norm(U, axis=1)
    s = 30.0 / mag.max()
    P = xyz + s * U
    ax = fig.add_subplot(1, len(sel), k + 1, projection="3d")
    polys, cols = [], []
    for q in quads:
        ii = [idx[int(n)] for n in q]
        polys.append(P[ii])
        cols.append(mag[ii].mean() / mag.max())
    ax.add_collection3d(Poly3DCollection(polys, facecolors=plt.cm.viridis(np.array(cols)), edgecolor="#333333",
                                         linewidths=0.05, alpha=0.85))
    ax.set_xlim(-90, 90); ax.set_ylim(-140, 140); ax.set_zlim(-200, 200)
    ax.set_box_aspect((180, 280, 400))
    ax.set_axis_off()
    ax.view_init(elev=18, azim=-58)
    share = max((v, kk) for kk, v in sh[mi].items() if kk not in ("f_Hz",))
    ax.set_title(f"Mode {mi + 1}: {d['fA2d'][mi]:.1f} Hz\n{label}", fontsize=8)
save(fig, "fig_s1_10_5_fe_modes")
