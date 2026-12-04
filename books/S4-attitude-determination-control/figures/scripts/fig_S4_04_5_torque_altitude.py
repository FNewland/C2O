#!/usr/bin/env python3
"""Fig 4.5: worst-case torque magnitudes for EOSAT-1 against altitude, aocs.yaml inputs, NRLMSIS 2.0
density for F10.7 = 70/140/200 (analysis/ch04_disturbances.py)."""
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
alts = np.arange(300.0, 801.0, 10.0)
tab = d.altitude_table(alts, dates, geo)
fig, ax = plt.subplots(figsize=(6.2, 3.8))
ax.semilogy(alts, [x["mag"] for x in tab], color=C["a4"], label="residual dipole (polar field)")
ax.semilogy(alts, [x["gg"] for x in tab], color=C["a3"], label="gravity gradient (45°)")
ax.semilogy(alts, [x["srp"] for x in tab], color=C["a5"], label="solar pressure")
ax.fill_between(alts, [x["aero"][70.0] for x in tab], [x["aero"][200.0] for x in tab], color=C["band"])
ax.semilogy(alts, [x["aero"][140.0] for x in tab], color=C["a1"], label="aerodynamic, F10.7 140 (band 70–200)")
ax.axvline(513, color=C["grey"], ls="--", lw=0.8); ax.text(517, 4e-6, "EOSAT-1\n513 km", fontsize=7.5, color=C["grey"])
ax.set_xlabel("altitude [km]"); ax.set_ylabel("torque [N m]"); ax.set_ylim(1e-10, 1e-5); ax.set_xlim(300, 800)
ax.legend(fontsize=7.5, loc="lower left")
save(fig, "fig_S4_04_5_torque_altitude.png")

