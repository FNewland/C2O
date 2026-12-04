#!/usr/bin/env python3
"""Figure 5.2: CLTU rejection probability versus uplink Eb/N0 (data from analysis/ch05_cltu.json)."""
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
import json
import numpy as np
d = json.load(open(ANA / "ch05_cltu.json"))
g = np.array(d["curve_grid_db"])
fig, ax = plt.subplots(figsize=(6.0, 3.6))
for k, lab in [("curve_32_sec", "32-byte frame, 5 blocks, correction mode"),
               ("curve_32_det", "32-byte frame, 5 blocks, detection mode"),
               ("curve_1024_sec", "1024-byte frame, 147 blocks, correction mode")]:
    ax.semilogy(g, 1 - np.array(d[k]), label=lab)
ax.axhline(0.01, ls="--", color="#888888", lw=0.8)
ax.text(4.1, 0.012, "1 % CLTU rejection", fontsize=7, color="#555555")
ax.axvline(9.6, ls=":", color="#555555", lw=0.8)
ax.text(9.7, 0.3, "9.6 dB", fontsize=7, color="#555555")
ax.set_xlim(4, 14); ax.set_ylim(1e-7, 1)
ax.set_xlabel("Uplink Eb/N0 at the BCH decoder input (dB)")
ax.set_ylabel("Probability the CLTU is rejected")
ax.legend(fontsize=7, frameon=False, loc="lower left")
save(fig, "fig_s8_05_2_cltu_rejection.png")
