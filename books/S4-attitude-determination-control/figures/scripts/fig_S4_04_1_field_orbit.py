#!/usr/bin/env python3
"""Fig 4.1: field magnitude and direction along the first EOSAT-1 orbit of the epoch: simulator tilted
dipole against IGRF-14 (analysis/ch04_disturbances.py; SGP4 from orbit.yaml)."""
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
from ch02_frames_quaternions import R3

t, r, v, jd, gm = d.orbit_track(days=d.PERIOD / 86400, step=20.0)
Bi = np.array([d.igrf_eci(ri, g) for ri, g in zip(r, gm)])
Bs = np.array([d.sim_dipole_eci(ri, g) for ri, g in zip(r, gm)])
Bd = np.array([R3(-g) @ d.igrf_ecef(R3(g) @ ri, nmax=1) for ri, g in zip(r, gm)])
mi, ms, md = (np.linalg.norm(x, axis=1) for x in (Bi, Bs, Bd))
ang = lambda a, b: np.degrees(np.arccos(np.clip(np.einsum("ij,ij->i", a, b) / np.linalg.norm(a, axis=1) / np.linalg.norm(b, axis=1), -1, 1)))
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.6, 4.8), sharex=True)
tm = t / 60
a1.plot(tm, mi * 1e6, color=C["ink"], lw=1.2, label="IGRF-14, degree 13")
a1.plot(tm, ms * 1e6, color=C["a2"], lw=1.0, label="simulator tilted dipole")
a1.plot(tm, md * 1e6, color=C["a1"], lw=0.9, ls="--", label="IGRF-14 centred dipole (n = 1)")
a1.set_ylabel("|B| [µT]"); a1.legend(fontsize=7, loc="upper right", ncol=1)
a2.plot(tm, ang(Bi, Bs), color=C["a2"], lw=1.0, label="simulator dipole vs IGRF")
a2.plot(tm, 180 - ang(Bi, Bs), color=C["a2"], lw=1.0, ls=":", label="simulator dipole, sign reversed, vs IGRF")
a2.plot(tm, ang(Bi, Bd), color=C["a1"], lw=0.9, ls="--", label="centred dipole vs IGRF")
a2.set_ylabel("direction error [deg]"); a2.set_xlabel("time from epoch [min]")
a2.set_ylim(0, 185); a2.legend(fontsize=7, loc="center right")
a2.set_xlim(0, tm[-1])
save(fig, "fig_S4_04_1_field_orbit.png")

