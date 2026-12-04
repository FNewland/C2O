#!/usr/bin/env python3
"""Figure 6.3: uplink Doppler for three passes against the acquisition window (analysis/ch06_acquisition.json)."""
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
d = json.load(open(ANA / "ch06_acquisition.json"))
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for p in d["passes"]:
    ax.plot(np.array(p["t"]), np.array(p["fd"]) / 1e3, label=f"max elevation {p['emax']:.0f}°")
w = 60.0
tc = d["tcxo_hz"] / 1e3
ax.axhspan(-w, w, color="#dbe6f1", alpha=0.5, zorder=0, lw=0)
ax.axhline(w, color="#1f4e79", lw=0.8, ls="--"); ax.axhline(-w, color="#1f4e79", lw=0.8, ls="--")
ax.text(-290, w - 4.5, "receiver acquisition window ±60 kHz (E5)", fontsize=7, color="#1f4e79")
fmax = d["passes"][0]["fd_max_hz"] / 1e3
for s in (1, -1):
    ax.axhspan(s * fmax, s * (fmax + tc), color="#c0504d", alpha=0.25, lw=0)
ax.text(140, fmax + tc + 1.2, f"+ TCXO ±{tc:.2f} kHz", fontsize=7, color="#c0504d")
ax.set_xlabel("Time from closest approach (s)")
ax.set_ylabel("Uplink Doppler at 2025 MHz (kHz)")
ax.set_xlim(-300, 300); ax.set_ylim(-68, 68)
ax.legend(fontsize=7, frameon=False, loc="lower left", bbox_to_anchor=(0.0, 0.14))
save(fig, "fig_s8_06_3_acquisition.png")
