#!/usr/bin/env python3
"""Figure 2.3 -- cross-track and along-track GSD across the swath, flat vs spherical Earth."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as cp  # noqa: E402
cp.apply_style()
import matplotlib.pyplot as plt  # noqa: E402

p = np.array(json.load(open(VOL / "analysis" / "ch02_geometry.json"))["profile_513"])
eta, ground, gc, ga, gflat, offflat = p.T
fig, ax = plt.subplots(figsize=(7.0, 4.3))
x = np.concatenate([-ground[::-1], ground])
def mirror(a):
    return np.concatenate([a[::-1], a])
ax.plot(x, mirror(gc), label="cross-track GSD, spherical Earth", color=cp.COLORS["accent"])
ax.plot(x, mirror(ga), label="along-track GSD, spherical Earth", color=cp.COLORS["accent_2"])
ax.plot(np.concatenate([-offflat[::-1], offflat]), mirror(gflat), "--", label="cross-track GSD, flat Earth",
        color=cp.COLORS["grey"], lw=1.4)
ax.set_xlabel("Cross-track ground distance from nadir (km)")
ax.set_ylabel("GSD (m)")
ax.set_xlim(-140, 140)
ax.legend(loc="upper center")
ax.text(0, gc[0] - 0.35, f"{gc[0]:.2f} m at nadir", ha="center", fontsize=8.5)
ax.text(ground[-1], gc[-1] + 0.15, f"{gc[-1]:.1f} m", ha="right", fontsize=8.5, color=cp.COLORS["accent"])
ax.set_ylim(32.5, 38)
cp.save(fig, "fig_P1_02_3_gsd_across", VOL / "figures" / "out")
