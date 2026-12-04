#!/usr/bin/env python3
"""Figure 6.4: BPSK loss from carrier-loop phase jitter versus loop bandwidth (analysis/ch06_phase_noise.json)."""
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
d = json.load(open(ANA / "ch06_phase_noise.json"))
bl = np.array(d["curve_bl"])
fig, ax = plt.subplots(figsize=(6.0, 3.6))
for lw in (1, 10, 100):
    y = np.array([float(v) for v in d[f"curve_loss_{lw}"]])
    y[~np.isfinite(y)] = np.nan
    ax.semilogx(bl, y, label=f"linewidth {lw} Hz")
ax.axvline(300, color="#888888", ls=":", lw=0.8)
ax.text(320, 2.6, "B_L = 300 Hz", fontsize=7, color="#555555")
ax.set_ylim(0, 3); ax.set_xlim(10, 2000)
ax.set_xlabel("Carrier-loop noise bandwidth B_L (Hz)")
ax.set_ylabel("Eb/N0 loss at BER 1e-5 (dB)")
ax.legend(fontsize=7, frameon=False)
save(fig, "fig_s8_06_4_phase_noise_loss.png")
