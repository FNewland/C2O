#!/usr/bin/env python3
"""Fig 4.4: body-frame wheel momentum needed to hold the nominal attitude over three orbits, simulator
model (S) and worst-case model (W) (analysis/ch04_disturbances.py)."""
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

import ch04_disturbances as d

t = np.arange(0.0, 3 * d.PERIOD + 1e-6, 10.0)
r, v, jd = d.propagate(t)
gm = np.array([d.gmst(j) for j in jd])
fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.2), sharey=True)
for ax, (mod, fld, title) in zip(axs, (("S", "dipole", "simulator model as coded (S)"), ("W", "igrf", "worst case: offset across flow, IGRF (W)"))):
    tq, _ = d.torques_nominal(t, r, v, jd, gm, mod, field=fld)
    h = d.wheel_momentum(t, sum(tq.values())) * 1e3
    for k, col in enumerate((C["a1"], C["a2"], C["a3"])):
        ax.plot(t / d.PERIOD, h[:, k], color=col, lw=1.0, label="XYZ"[k] + " body")
    ax.plot(t / d.PERIOD, np.linalg.norm(h, axis=1), color=C["ink"], lw=1.2, ls="--", label="|h|")
    ax.set_title(title, fontsize=8); ax.set_xlabel("orbits"); ax.axhline(0, color=C["light"], lw=0.5)
axs[0].set_ylabel("wheel momentum [mN m s]"); axs[0].legend(fontsize=7, loc="upper left")
save(fig, "fig_S4_04_4_momentum.png")

