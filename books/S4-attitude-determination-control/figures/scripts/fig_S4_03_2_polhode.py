#!/usr/bin/env python3
"""Fig 3.2: polhodes on the momentum ellipsoid for the configured (stowed) principal moments
(analysis/ch03_rigid_body.py)."""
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

import ch03_rigid_body as rb

ev, V = np.linalg.eigh(rb.I_CFG)
Ip = np.diag(ev)
w0, h, W, Q = rb.tumble()
Hm = np.linalg.norm(rb.I_CFG @ w0)
fig = plt.figure(figsize=(6.2, 5.4))
ax = fig.add_subplot(projection="3d"); ax.set_proj_type("ortho")
u, v = np.mgrid[0:2 * np.pi:60j, 0:np.pi:30j]
ax.plot_wireframe(Hm * np.cos(u) * np.sin(v), Hm * np.sin(u) * np.sin(v), Hm * np.cos(v), color=C["light"], lw=0.3)
# family of polhodes (momentum vector in principal axes) for fixed |H|
for frac in (0.15, 0.4, 0.7, 0.98, 1.02, 1.3, 1.7, 2.3):
    # initial momentum direction mostly along max (frac<1) or min axis
    if frac < 1:
        wv = np.array([0.0, frac, 1.0])      # principal order: min, mid, max
    else:
        wv = np.array([1.0, 1 / frac, 0.0])
    Hv = wv / np.linalg.norm(wv) * Hm
    w = Hv / ev
    Wp, _ = rb.rk4_free(Ip, w, 0.5, 800)
    Hp = Wp * ev
    for sgn in (1, -1):
        ax.plot(sgn * Hp[:, 0], Hp[:, 1], sgn * Hp[:, 2], color=C["grey"], lw=0.7)
Hs = (W @ V) * ev
ax.plot(Hs[:, 0], Hs[:, 1], Hs[:, 2], color=C["a2"], lw=1.6, label="WE3.2 tumble, 14 °/s")
for k, lab in enumerate(("min axis\n0.060 kg m²", "mid axis\n0.150", "max axis\n0.180")):
    e = np.zeros(3); e[k] = 1.25 * Hm
    ax.plot([0, e[0]], [0, e[1]], [0, e[2]], color=C["a1"], lw=0.8)
    ax.text(*e, lab, fontsize=7, color=C["a1"])
ax.set_box_aspect((1, 1, 1)); ax.axis("off"); ax.view_init(18, 35)
ax.legend(loc="lower left", fontsize=7.5)
save(fig, "fig_S4_03_2_polhode.png")

