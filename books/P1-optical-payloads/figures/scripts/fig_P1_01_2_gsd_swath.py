#!/usr/bin/env python3
"""Figure 1.2 -- GSD versus swath of flown imagers, EOSAT-1 marked.

Data from analysis/ch01_requirements.json (comparators, each with its
SOURCES.md key). GSD ranges drawn as bars. Lines of constant pixel count
(swath / GSD) for 2 000, 8 192 and 30 000 pixels.
"""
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

r1 = json.load(open(VOL / "analysis" / "ch01_requirements.json"))
fig, ax = plt.subplots(figsize=(7.2, 5.0))
gs = np.logspace(0, 3, 50)
for npx, ls in ((2000, ":"), (8192, "--"), (30000, "-.")):
    ax.plot(gs, npx * gs / 1e3, ls, color=cp.COLORS["grey_light"], lw=1.2, zorder=1)
    xl = {2000: 300.0, 8192: 75.0, 30000: 21.0}[npx]
    ax.text(xl, npx * xl / 1e3 * 1.15, f"{npx:,} px".replace(",", " "), color=cp.COLORS["grey"], fontsize=8, rotation=33)
for k, c in enumerate(r1["comparators"]):
    col = cp.COLORS["accent_2"] if c["key"] == "config" else cp.SERIES[k % 7]
    if c["key"] == "config":
        col = cp.COLORS["accent_2"]
    else:
        col = cp.COLORS["accent"]
    ax.plot([c["gsd_lo"], c["gsd_hi"]], [c["swath_km"]] * 2, color=col, lw=3, solid_capstyle="round", zorder=3)
    ax.scatter([c["gsd_mid"]], [c["swath_km"]], s=60 if c["key"] == "config" else 30, color=col, zorder=4,
               marker="*" if c["key"] == "config" else "o")
    pos = {"EOSAT": (45, 420, "left"), "HawkEye": (110, 70, "left"), "Landsat": (36, 130, "left"),
           "Sentinel": (5.5, 600, "left"), "TriScape": (5.6, 15.5, "left"), "Dove Classic": (1.1, 12.5, "left"),
           "SuperDove": (4.6, 48, "left")}
    tx, ty, ha = next(v for k_, v in pos.items() if k_ in c["name"])
    ax.annotate(f"{c['name']}  [{c['key']}]" if c["key"] != "config" else c["name"], xy=(c["gsd_mid"], c["swath_km"]),
                xytext=(tx, ty), fontsize=8, va="center", ha=ha, color=col,
                arrowprops=dict(arrowstyle="-", color=cp.COLORS["grey_light"], lw=0.7))
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlim(1, 1000)
ax.set_ylim(5, 2000)
ax.set_xlabel("Ground sample distance at nadir (m)")
ax.set_ylabel("Swath or frame width (km)")
cp.save(fig, "fig_P1_01_2_gsd_swath", VOL / "figures" / "out")
