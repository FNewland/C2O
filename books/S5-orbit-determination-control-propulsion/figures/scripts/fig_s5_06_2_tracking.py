#!/usr/bin/env python3
"""Figure 6.2: EOSAT-1 contact (range-measurement) timeline over 48 h from t0 for
the five stations of orbit.yaml, with the sub-satellite latitude
(analysis/ch06_tracking_geometry.py). Output: figures/out/fig_s5_06_2_tracking.png."""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
sys.path.insert(0, str(VOL / "analysis"))
import ch06_tracking_geometry as T  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white"})
prop, gss, t0 = T.build()
t, el, rng, rr, lat = T.sweep(prop, gss, t0)
fig, (ax0, ax1) = plt.subplots(2, 1, figsize=(6.8, 4.4), sharex=True,
                               gridspec_kw={"height_ratios": [1.3, 1]})
cols = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#00838f"]
for j, g in enumerate(gss):
    vis = el[:, j] >= g.min_elevation_deg
    ax0.fill_between(t, j - 0.35, j + 0.35, where=vis, color=cols[j], step="mid", lw=0)
ax0.set_yticks(range(len(gss))); ax0.set_yticklabels([g.name for g in gss])
ax0.set_ylim(-0.6, len(gss) - 0.4)
ax0.set_title("Contacts above the 5° mask (range measurements possible)", fontsize=9, loc="left")
anyv = (el >= 5.0).any(axis=1)
ax1.plot(t, lat, color="#bdbdbd", lw=0.8)
ax1.plot(np.where(anyv, t, np.nan), np.where(anyv, lat, np.nan), color="#1f4e79", lw=1.4)
ax1.set_ylabel("Sub-satellite\nlatitude (deg)")
ax1.set_ylim(-90, 90); ax1.set_yticks([-90, -45, 0, 45, 90])
ax1.set_xlabel("Hours from 2026-08-20 12:00 UTC")
ax1.set_xlim(0, 48); ax1.set_xticks(range(0, 49, 6))
ax1.grid(True, color="#e0e0e0", lw=0.5)
ax1.set_title("Sub-satellite latitude, dark where at least one station is in contact", fontsize=9, loc="left")
fig.tight_layout()
fig.savefig(VOL / "figures" / "out" / "fig_s5_06_2_tracking.png", dpi=200)
