#!/usr/bin/env python3
"""Figure 6.2: receiver level diagram for the assumed line-up (analysis/ch06_receiver_spec.json)."""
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
d = json.load(open(ANA / "ch06_receiver_spec.json"))
st = d["lineup"]
names = ["Receiver\ninput"] + [s["stage"].replace(" + ", "\n+ ").replace(" (", "\n(") for s in st]
sig = [d["prx_in_5deg_dbm"]] + [s["signal_dbm"] for s in st]
import math
noise = [-228.6 + 30 + 10 * math.log10(4000 * 290.0)] + [s["noise_dbm_4khz"] for s in st]
x = list(range(len(names)))
fig, ax = plt.subplots(figsize=(6.6, 3.8))
ax.step(x, sig, where="mid", marker="o", ms=4, label="Signal at 5° elevation, 53 dBW ground EIRP")
ax.step(x, noise, where="mid", marker="s", ms=4, label="Noise in 4 kHz (antenna + receiver)")
for xi, s, n in zip(x, sig, noise):
    ax.text(xi, s + 2, f"{s:.0f}", ha="center", fontsize=6.5)
ax.set_xticks(x); ax.set_xticklabels(names, fontsize=6.5)
ax.set_ylabel("Level (dBm)")
ax.set_ylim(-145, -25)
ax.text(len(x) - 1, -140, f"cascade NF {d['lineup_nf_db']:.2f} dB\n(requirement 3.5 dB)", ha="right", fontsize=7)
ax.legend(fontsize=7, frameon=False, loc="upper left")
save(fig, "fig_s8_06_2_level_diagram.png")
