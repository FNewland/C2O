#!/usr/bin/env python3
"""Figure 6.1: PDOP and number of GPS satellites in view over one EOSAT-1 orbit
for a zenith antenna, idealised 24-satellite constellation, masks 0 and 10 deg
about the local horizontal (analysis/ch06_gps_error_budget.py G3).
Output: figures/out/fig_s5_06_1_pdop.png (200 dpi)."""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
sys.path.insert(0, str(VOL / "analysis"))
import ch06_gps_error_budget as G  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.spines.top": False, "figure.facecolor": "white"})
t, p, n = G.pdop_series(0.0)
t10, p10, n10 = G.pdop_series(10.0)
fig, ax = plt.subplots(figsize=(6.5, 3.6))
ax.plot(t, p, color="#1f4e79", lw=1.8, label="PDOP, 0° mask")
ax.plot(t10, p10, color="#c55a11", lw=1.4, ls="--", label="PDOP, 10° mask")
ax.axhline(1.8, color="#6e6e6e", lw=0.8, ls=":")
ax.text(1, 1.85, "simulator initial PDOP 1.8", fontsize=7.5, color="#6e6e6e")
ax.set_ylim(0, 6); ax.set_xlim(0, 94.5)
ax.set_xlabel("Minutes from 2026-08-20 12:00 UTC")
ax.set_ylabel("PDOP")
ax2 = ax.twinx()
ax2.step(t, n, where="post", color="#2e7d32", lw=1.0, alpha=0.8, label="Satellites in view, 0° mask")
ax2.set_ylim(0, 14); ax2.set_ylabel("Satellites in view")
ax2.spines["top"].set_visible(False)
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, frameon=False, fontsize=7.5, loc="upper right")
fig.tight_layout()
fig.savefig(VOL / "figures" / "out" / "fig_s5_06_1_pdop.png", dpi=200)
