#!/usr/bin/env python3
"""Fig 4.2: NRLMSIS 2.0 orbit-mean density along the EOSAT-1 track against F10.7 (= F10.7a, Ap 15)
(analysis/ch04_disturbances.py; pymsis version=2.0)."""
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
from ch02_frames_quaternions import R3, T0

t, r, v, jd, gm = d.orbit_track(days=d.PERIOD / 86400, step=60.0)
geo = np.array([d.ecef_to_geodetic(R3(g) @ ri) for ri, g in zip(r, gm)])
dates = np.array([np.datetime64(T0.replace(tzinfo=None)) + np.timedelta64(int(ti), "s") for ti in t])
F = np.arange(65, 251, 5.0)
rho = [d.msis_density(dates, geo[:, 0], geo[:, 1], geo[:, 2] / 1e3, f).mean() for f in F]
fig, ax = plt.subplots(figsize=(6.0, 3.4))
ax.semilogy(F, rho, color=C["a1"], lw=1.2, label="NRLMSIS 2.0, mean over the first orbit of the epoch, Ap 15")
for f in d.F107_CASES:
    rr = d.msis_density(dates, geo[:, 0], geo[:, 1], geo[:, 2] / 1e3, f).mean()
    ax.plot(f, rr, "o", color=C["a1"], mfc="white")
    ax.annotate(f"F10.7 = {f:.0f}", (f, rr), (f + 5, rr * 0.7), fontsize=7)
ax.axhline(d.DIST["rho_kgm3"], color=C["a2"], ls="--", lw=0.9)
ax.text(70, d.DIST["rho_kgm3"] * 1.12, "aocs.yaml rho_kgm3 = 2.0e-12 (set at 450 km)", fontsize=7, color=C["a2"])
ax.set_ylim(3e-14, 4e-12)
ax.set_xlabel("F10.7 = F10.7a [sfu]"); ax.set_ylabel("density [kg m⁻³]")
ax.legend(loc="lower right", fontsize=7.5)
save(fig, "fig_S4_04_2_density.png")

