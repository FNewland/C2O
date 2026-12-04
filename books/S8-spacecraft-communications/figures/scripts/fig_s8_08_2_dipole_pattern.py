#!/usr/bin/env python3
"""Figure 8.2: E- and H-plane gain of the short and half-wave dipoles (closed forms; directivities from analysis/ch08_directivity.py)."""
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
import math
import numpy as np
th = np.linspace(1e-3, 2 * math.pi - 1e-3, 1440)
short = np.sin(th) ** 2
half = (np.cos(math.pi / 2 * np.cos(th)) / np.sin(th)) ** 2
half = np.nan_to_num(half)
fig = plt.figure(figsize=(7.0, 3.4))
ax1 = fig.add_subplot(1, 2, 1, projection="polar")
for u, D, lab in ((short, 1.5, "short dipole, 1.76 dBi"), (half, 1.6409, "half-wave dipole, 2.15 dBi")):
    g = 10 * np.log10(np.maximum(u / u.max() * D, 1e-4))
    ax1.plot(th, np.maximum(g, -20) + 20, label=lab)
ax1.set_theta_zero_location("N"); ax1.set_theta_direction(-1)
ax1.set_rticks([0, 10, 20, 22.15]); ax1.set_yticklabels(["-20", "-10", "0 dBi", ""], fontsize=6)
ax1.set_title("E-plane (dipole axis vertical)", fontsize=8)
ax1.legend(fontsize=6.5, frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.32))
ax2 = fig.add_subplot(1, 2, 2, projection="polar")
ax2.plot(th, np.full_like(th, 20 + 2.15), color="#c0504d")
ax2.plot(th, np.full_like(th, 20 + 1.76), color="#1f4e79")
ax2.set_rticks([0, 10, 20, 22.15]); ax2.set_yticklabels(["-20", "-10", "0 dBi", ""], fontsize=6)
ax2.set_title("H-plane (omnidirectional)", fontsize=8)
fig.tight_layout()
save(fig, "fig_s8_08_2_dipole_pattern.png")
