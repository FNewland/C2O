#!/usr/bin/env python3
"""Fig 2.1: ECI, LVLH and EOSAT-1 body frames along the orbit, drawn in the orbit plane
(orbit.yaml radius; aocs_basic.BODY_FROM_LVLH)."""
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

fig, ax = plt.subplots(figsize=(6.4, 6.0))
ax.set_aspect("equal"); ax.axis("off")
Re, r = 1.0, 1.0 + 513 / 6378 * 3.2      # radius exaggerated for clarity
th = np.linspace(0, 2 * np.pi, 400)
ax.fill(Re * np.cos(th), Re * np.sin(th), color=C["band"], ec=C["a1"], lw=0.8)
ax.plot(r * np.cos(th), r * np.sin(th), color=C["grey"], lw=0.8, ls="--")
L = 0.32
for k, a in enumerate(np.radians([90, 30, 330, 270, 210, 150])):
    p = r * np.array([np.cos(a), np.sin(a)])
    vel = np.array([-np.sin(a), np.cos(a)])        # counter-clockwise motion
    nad = -p / r
    # LVLH: x ~ velocity, z = nadir (y = -orbit normal, into the page)
    ax.annotate("", p + L * vel, p, arrowprops=dict(arrowstyle="-|>", color=C["a2"], lw=1.1))
    ax.annotate("", p + L * nad, p, arrowprops=dict(arrowstyle="-|>", color=C["a2"], lw=1.1))
    # body: X = x_LVLH, Z = -z_LVLH (zenith); Y = +orbit normal (out of the page)
    ax.annotate("", p - L * nad * 0.9, p, arrowprops=dict(arrowstyle="-|>", color=C["a1"], lw=1.1))
    ax.plot(*p, "o", ms=5, mfc="white", mec=C["a1"])
    ax.plot(*p, ".", ms=2.5, color=C["a1"])
    if k == 0:
        ax.text(*(p + L * vel + [-0.05, 0.05]), "x$_{L}$ = X$_{B}$", color=C["ink"], fontsize=8, ha="right")
        ax.text(*(p + L * nad + [0.04, 0.0]), "z$_{L}$ (nadir)", color=C["a2"], fontsize=8)
        ax.text(*(p - 0.9 * L * nad + [0.04, 0.0]), "Z$_{B}$ (zenith)", color=C["a1"], fontsize=8)
        ax.text(*(p + [0.07, -0.09]), "Y$_{B}$ out of page\ny$_{L}$ into page", color=C["ink"], fontsize=7)
# ECI axes at the centre (schematic: orbit plane only)
ax.annotate("", (0.55, 0), (0, 0), arrowprops=dict(arrowstyle="-|>", color=C["ink"], lw=0.9))
ax.text(0.57, -0.06, "to ascending node", fontsize=7)
ax.text(0, -0.25, "Earth", ha="center", color=C["a1"], fontsize=8)
ax.annotate("motion", r * np.array([np.cos(np.radians(60)), np.sin(np.radians(60))]) * 1.12,
            r * np.array([np.cos(np.radians(45)), np.sin(np.radians(45))]) * 1.12,
            arrowprops=dict(arrowstyle="-|>", color=C["grey"]), fontsize=7, color=C["grey"])
ax.text(-1.9, -2.15, "orange: LVLH (x$_{L}$ velocity side, z$_{L}$ nadir)   blue: EOSAT-1 body in NOMINAL", fontsize=7.5)
ax.set_xlim(-2.0, 2.0); ax.set_ylim(-2.25, 2.05)
save(fig, "fig_S4_02_1_frames.png")

