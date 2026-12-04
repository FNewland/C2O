#!/usr/bin/env python3
"""Figure 7.3: EKF along-track and radial position error with the filter's 3-sigma envelope for two
process-noise tunings, sigma_a = 5e-7 and 8e-6 m/s^2, truth with unmodelled drag
(analysis/ch07_ekf_gps.py K1, K2). Output: figures/out/fig_s5_07_3_ekf.png (200 dpi)."""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

VOL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(VOL / "analysis"))
import ch07_odlib as O  # noqa: E402
import ch07_ekf_gps as K  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
times = np.arange(0.0, K.HOURS * 3600 + 0.1, K.DT)
Xs, _ = O.sgp4_truth(times)
Xt = O.propagate(Xs[0], times, kdrag=1.0)
fig, axs = plt.subplots(2, 1, figsize=(6.8, 4.6), sharex=True)
for ax, sa in zip(axs, (5e-7, 8e-6)):
    _, _, err, sig = K.run(Xt, sa, 11)
    t = times / 3600.0
    ax.plot(t, err[:, 1], color="#1f4e79", lw=0.8, label="along-track error")
    ax.fill_between(t, -3 * sig[:, 1], 3 * sig[:, 1], color="#e8eef5", label="±3σ along-track (filter)")
    ax.plot(t, err[:, 0], color="#c55a11", lw=0.8, label="radial error")
    ax.set_ylim(-20, 20); ax.set_ylabel("Error (m)")
    ax.set_title(f"σ_a = {sa:.0e} m/s²", fontsize=9, loc="left")
axs[0].legend(frameon=False, fontsize=7.5, loc="upper right", ncol=3)
axs[1].set_xlabel("Hours from 2026-08-20 12:00 UTC"); axs[1].set_xlim(0.25, 6)
fig.tight_layout()
fig.savefig(VOL / "figures" / "out" / "fig_s5_07_3_ekf.png", dpi=200)
