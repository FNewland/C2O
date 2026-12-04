#!/usr/bin/env python3
"""Figure 7.4: TT&C node temperature over three 10-minute passes (analysis/ch07_pa_thermal.json)."""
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
d = json.load(open(ANA / "ch07_pa_thermal.json"))
fig, ax = plt.subplots(figsize=(6.2, 3.6))
for k, lab in (("sink20", "structure at 20 °C"), ("sink40", "structure at 40 °C")):
    t = np.array(d[k]["hist_t"]) / 60; T = np.array(d[k]["hist_T"])
    ax.plot(t, T, label=lab)
for x0 in (0, 30, 60):
    ax.axvspan(x0, x0 + 10, color="#f3dcdb", alpha=0.6, lw=0)
ax.axhline(55, color="#d08a1a", ls="--", lw=0.9); ax.text(88, 55.6, "yellow 55 °C", fontsize=7, ha="right", color="#d08a1a")
ax.axhline(65, color="#c0504d", ls="--", lw=0.9); ax.text(88, 65.6, "red 65 °C", fontsize=7, ha="right", color="#c0504d")
ax.text(1, 18, "TX on (shaded): 9.35 W into the node", fontsize=7)
ax.set_xlabel("Time (min)"); ax.set_ylabel("TT&C node temperature (°C)")
ax.set_xlim(0, 90); ax.set_ylim(15, 70)
ax.legend(fontsize=7, frameon=False, loc="center right")
save(fig, "fig_s8_07_4_thermal_transient.png")
