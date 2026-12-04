#!/usr/bin/env python3
"""Figure 8.1: the E2 single-patch pattern against the uniform-hemisphere gain bound (analysis/ch08_directivity.json)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
OUTDIR = VOL / "figures" / "out"
ANA = VOL / "analysis"
plt.rcParams.update({
    "font.family": ["DejaVu Sans"], "font.size": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e3e3e3", "grid.linewidth": 0.6,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "axes.prop_cycle": matplotlib.cycler(color=["#1f4e79", "#c0504d", "#4f8f3a", "#8064a2", "#d08a1a", "#555555"]),
})
def save(fig, name):
    fig.savefig(OUTDIR / name, dpi=200, bbox_inches="tight")
    print("wrote", OUTDIR / name)
import json, math
import numpy as np
d = json.load(open(ANA / "ch08_directivity.json"))
q = 1.23
a = np.linspace(0, 90, 451)
g = 10 * np.log10(2 * (q + 1)) + 10 * q * np.log10(np.maximum(np.cos(np.radians(a)), 1e-9))
fig, ax = plt.subplots(figsize=(6.0, 3.6))
ax.plot(a, np.maximum(g, -10), label="cos^q patch model (E2), q = 1.23, 6.49 dBi peak")
ax.axhline(3.01, color="#c0504d", ls="--", lw=0.9, label="uniform hemisphere bound, 3.01 dBi")
ax.axhline(-10, color="#888888", ls=":", lw=0.8)
ax.text(2, -9.3, "back-hemisphere floor -10 dBi (E2)", fontsize=7, color="#555555")
x3 = d["angle_3dBi_deg"]
ax.axvline(x3, color="#888888", lw=0.8)
ax.text(x3 + 1, 5.5, f"{x3:.1f}°", fontsize=7)
ax.axvline(d["hpbw_deg"] / 2, color="#4f8f3a", lw=0.8, ls="-.")
ax.text(d["hpbw_deg"] / 2 - 1, -6, f"half-power {d['hpbw_deg']/2:.1f}°", fontsize=7, ha="right", color="#4f8f3a")
ax.set_xlabel("Angle off boresight (deg)"); ax.set_ylabel("Gain (dBi)")
ax.set_xlim(0, 90); ax.set_ylim(-11, 8)
ax.legend(fontsize=7, frameon=False, loc="lower left", bbox_to_anchor=(0.0, 0.12))
save(fig, "fig_s8_08_1_patch_vs_hemisphere.png")
