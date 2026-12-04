#!/usr/bin/env python3
"""Figure 5.4: Monte Carlo lifetime distribution of EOSAT-1 from 513 km for the
configured and the geometry-based drag area (analysis/ch05_lifetime_band.py,
2000 samples each, seed 5). Output: figures/out/fig_s5_05_4_band.png (200 dpi)."""
import sys, math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
sys.path.insert(0, str(VOL / "analysis"))
import ch05_lifetime_band as MB  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white"})
cfg, _, _ = MB.run(12.40 / (2.2 * 77.9))
geo, _, _ = MB.run(0.082716 + 0.285912 * 2 / math.pi)
fig, ax = plt.subplots(figsize=(6.5, 3.8))
bins = np.arange(0, 30.5, 0.5)
ax.hist(geo, bins=bins, color="#c55a11", alpha=0.75, label="Geometry-based area 0.265 m² (B ≈ 21 kg/m²)")
ax.hist(cfg, bins=bins, color="#1f4e79", alpha=0.75, label="Configured area (B = 77.9 kg/m²)")
for arr, c in ((cfg, "#1f4e79"), (geo, "#c55a11")):
    for p in np.percentile(arr, [5, 50, 95]):
        ax.axvline(p, color=c, lw=0.8, ls=":")
ax.axvline(5, color="#1f1f1f", lw=1.0)
ax.text(5.2, ax.get_ylim()[1] * 0.92, "5-year rule", fontsize=8)
ax.set_xlabel("Lifetime from 513 km (years after 20 August 2026)")
ax.set_ylabel("Samples (of 2000)")
ax.set_xlim(0, 30)
ax.legend(frameon=False, fontsize=8, loc="upper right")
fig.tight_layout()
fig.savefig(VOL / "figures" / "out" / "fig_s5_05_4_band.png", dpi=200)
