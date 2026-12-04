#!/usr/bin/env python3
"""Fig 1.3: EOSAT-1 unit placement in the body frame (geometry.yaml positions and boresights)."""
import math
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL / "analysis"))
OUT = VOL / "figures" / "out"
C = {"ink": "#1f1f1f", "a1": "#1f4e79", "a2": "#c55a11", "a3": "#2e7d32", "a4": "#6a1b9a",
     "a5": "#b8860b", "a6": "#00838f", "grey": "#6e6e6e", "light": "#bdbdbd", "band": "#e8eef5"}
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": C["ink"], "axes.labelcolor": C["ink"],
                     "xtick.color": C["ink"], "ytick.color": C["ink"],
                     "figure.facecolor": "white", "axes.facecolor": "white",
                     "savefig.facecolor": "white", "legend.frameon": False,
                     "mathtext.fontset": "dejavusans"})


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / name)

from ch02_frames_quaternions import load

g = load("geometry.yaml")
X, Y, Z = g["bus"]["size_m"]
fig = plt.figure(figsize=(6.6, 5.2))
ax = fig.add_subplot(projection="3d")
ax.set_proj_type("ortho")
# bus edges
xs, ys, zs = [-X / 2, X / 2], [-Y / 2, Y / 2], [-Z / 2, Z / 2]
for a in xs:
    for b in ys:
        ax.plot([a, a], [b, b], zs, color=C["ink"], lw=0.8)
for a in xs:
    for c in zs:
        ax.plot([a, a], ys, [c, c], color=C["ink"], lw=0.8)
for b in ys:
    for c in zs:
        ax.plot(xs, [b, b], [c, c], color=C["ink"], lw=0.8)
# wings at drive angle 0 (cell normal +X): plate in the Y-Z plane
for w in g["wings"]:
    s = 1 if w["mount_axis"][1] > 0 else -1
    span = 2 * w["panel_size_m"][0]; hz = w["panel_size_m"][1]
    y0, y1 = s * Y / 2, s * (Y / 2 + span)
    yy = [y0, y1, y1, y0, y0]; zz = [-hz / 2, -hz / 2, hz / 2, hz / 2, -hz / 2]
    ax.plot([0] * 5, yy, zz, color=C["a5"], lw=1.0)
    ax.plot([0, 0], [s * (Y / 2 + span / 2)] * 2, [-hz / 2, hz / 2], color=C["a5"], lw=0.5, ls=":")
L = 0.22
def arr(p, d, col, lab, ls="-"):
    p = np.array(p); d = np.array(d, float) / np.linalg.norm(d)
    ax.quiver(*p, *(L * d), color=col, lw=1.3, arrow_length_ratio=0.15, linestyle=ls)
    ax.text(*(p + 1.12 * L * d), lab, color=col, fontsize=7.5)
for st in g["star_trackers"]:
    arr(st["position_m"], st["boresight"], C["a1"], st["id"].upper())
arr(g["payload"]["position_m"], g["payload"]["boresight"], C["a2"], "imager (−Z, nadir)")
th = g["thrusters"][0]
arr(th["position_m"], [-1, 0, 0], C["a4"], "thruster plume (−X)")
for k, (v, lab) in enumerate((([1, 0, 0], "+X velocity"), ([0, 1, 0], "+Y orbit normal"), ([0, 0, 1], "+Z zenith"))):
    ax.quiver(0, 0, 0, *(0.6 * np.array(v)), color=C["grey"], lw=0.8, arrow_length_ratio=0.06)
    ax.text(*(0.64 * np.array(v)), lab, color=C["grey"], fontsize=7)
ax.set_xlim(-0.4, 0.4); ax.set_ylim(-0.6, 0.6); ax.set_zlim(-0.45, 0.45)
ax.set_box_aspect((0.8, 1.2, 0.9))
ax.set_xlabel("X [m]"); ax.set_ylabel("Y [m]"); ax.set_zlabel("Z [m]")
ax.view_init(elev=22, azim=-58)
ax.xaxis.pane.fill = ax.yaxis.pane.fill = ax.zaxis.pane.fill = False
ax.grid(False)
for a in (ax.xaxis, ax.yaxis, ax.zaxis):
    a.pane.set_edgecolor(C["light"])
ax.tick_params(labelsize=7)
save(fig, "fig_S4_01_3_unit_layout.png")

