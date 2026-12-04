#!/usr/bin/env python3
"""Fig 9.2 -- along-track displacement at TCA after a tangential impulse, vs lead time, for
EOSAT-1 at 513 km (Clohessy-Wiltshire), with the 500 m and 1 km targets and the ESSB-ST-U-007
12-hour warning case marked."""
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parents[1] / "out" / "fig_l2_9_2_cam.png"
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white"})
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#6e6e6e"]
MU, RE = 398600.4418e9, 6378.137e3
a = RE + 513e3
n = math.sqrt(MU / a ** 3)
T = 2 * math.pi / n
t = np.linspace(60, 48 * 3600, 3000)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for dv, c in zip((0.01, 0.03, 0.1, 0.3), C):
    s = np.abs((dv / n) * (4 * np.sin(n * t) - 3 * n * t))
    ax.loglog(t / 3600, s, color=c, lw=1.6, label=f"Δv = {dv*1000:.0f} mm/s")
for y, lab in ((500, "500 m"), (1000, "1 km")):
    ax.axhline(y, color="k", lw=0.7, ls="--")
    ax.text(0.04, y * 1.12, lab, fontsize=7.5)
ax.axvline(T / 3600, color=C[4], lw=0.8, ls=":")
ax.text(T / 3600 * 1.05, 3, "one orbit\n(94.9 min)", fontsize=7.5, color=C[4])
ax.axvline(5.85, color=C[1], lw=0.8, ls=":")
ax.text(5.85 * 1.05, 3, "lead left after\n12 h warning", fontsize=7.5, color=C[1])
ax.set_xlim(0.03, 48); ax.set_ylim(1, 2e5)
ax.set_xlabel("lead time from burn to TCA (h)")
ax.set_ylabel("along-track displacement at TCA (m)")
ax.legend(frameon=False, fontsize=8, loc="upper left")
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
