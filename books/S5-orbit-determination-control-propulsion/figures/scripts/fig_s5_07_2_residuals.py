#!/usr/bin/env python3
"""Figure 7.2: post-fit residuals of the 6 h batch fit to simulated EOSAT-1 GPS fixes, normalised by each
fix's 1-sigma (5 m x PDOP), with +/-3 bounds; white-noise case and the case with an added 3 m
Gauss-Markov error (analysis/ch07_batch_gps.py B1, B4). Output: figures/out/fig_s5_07_2_residuals.png."""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

VOL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(VOL / "analysis"))
import ch07_batch_gps as B  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
a = B.fit(6.0, verbose=False)
g = B.fit(6.0, gm_sigma=3.0, verbose=False)
fig, axs = plt.subplots(2, 1, figsize=(6.8, 4.6), sharex=True)
for ax, o, title in ((axs[0], a, "Simulator noise model (white)"),
                     (axs[1], g, "Simulator noise plus 3 m Gauss–Markov error, τ = 30 min")):
    t = o["times"] / 3600.0
    nr = o["R"] / (5.0 * o["pdop"])[:, None]
    for i, (c, lab) in enumerate(zip(["#1f4e79", "#c55a11", "#2e7d32"], ["x", "y", "z"])):
        ax.plot(t, nr[:, i], ".", ms=1.2, color=c, alpha=0.6, label=lab)
    # 10-minute running mean of the x residual shows correlation
    k = 75
    rm = np.convolve(nr[:, 0], np.ones(k) / k, mode="same")
    ax.plot(t, rm, color="#1f1f1f", lw=1.0, label="x, 10 min mean")
    for s in (-3, 3):
        ax.axhline(s, color="#6e6e6e", lw=0.8, ls="--")
    ax.set_ylim(-5, 5); ax.set_ylabel("Residual / σ")
    ax.set_title(f"{title}: normalised RMS {o['nrms']:.2f}", fontsize=9, loc="left")
axs[0].legend(frameon=False, fontsize=7.5, ncol=4, loc="lower right", markerscale=6)
axs[1].set_xlabel("Hours from 2026-08-20 12:00 UTC")
fig.tight_layout()
fig.savefig(VOL / "figures" / "out" / "fig_s5_07_2_residuals.png", dpi=200)
