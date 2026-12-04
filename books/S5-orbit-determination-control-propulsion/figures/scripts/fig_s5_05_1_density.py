#!/usr/bin/env python3
"""Figure 5.1: thermospheric density against altitude, NRLMSIS 2.1 global mean
(pymsis, computed by analysis/ch05_density.py) at F10.7 = 70, 140, 200 (Ap 12),
with the configuration's exponential model (mean activity) for comparison and
EOSAT-1's 513 km marked. Output: figures/out/fig_s5_05_1_density.png (200 dpi)."""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
sys.path.insert(0, str(VOL / "analysis"))
import ch05_density as D   # noqa: E402
import ch05_lifetime as L  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white"})
alts = np.arange(200, 801, 25)
fig, ax = plt.subplots(figsize=(6.5, 4.2))
cols = {70: "#1f4e79", 140: "#2e7d32", 200: "#c55a11"}
for f in (70, 140, 200):
    rho = [D.global_mean(h, f, nlat=13, nlt=8) for h in alts]
    ax.semilogx(rho, alts, color=cols[f], lw=1.8, label=f"NRLMSIS 2.1, F10.7 = {f}")
ax.semilogx([L.rho_exp(h) for h in alts], alts, color="#6e6e6e", lw=1.4, ls="--",
            label="Exponential model of the configuration (mean)")
ax.axhline(513, color="#1f1f1f", lw=0.8, ls=":")
ax.text(1.2e-15, 518, "EOSAT-1, 513 km", fontsize=8)
ax.set_xlabel("Density (kg/m³)")
ax.set_ylabel("Altitude (km)")
ax.set_xlim(1e-15, 1e-9)
ax.legend(frameon=False, fontsize=8, loc="upper right")
ax.grid(True, which="major", color="#e0e0e0", lw=0.5)
fig.tight_layout()
fig.savefig(VOL / "figures" / "out" / "fig_s5_05_1_density.png", dpi=200)
