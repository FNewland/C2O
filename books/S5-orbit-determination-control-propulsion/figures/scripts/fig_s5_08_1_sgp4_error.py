#!/usr/bin/env python3
"""Figure 8.1: SGP4 minus numerical (J2-J4) position of EOSAT-1 in RIC over 7 days, the numerical orbit
fitted to SGP4 over day 1; without drag and with the configuration's drag (analysis/ch08_sgp4_vs_numerical.py).
Output: figures/out/fig_s5_08_1_sgp4_error.png (200 dpi)."""
import sys, subprocess, tempfile
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

VOL = Path(__file__).resolve().parents[2]
tmp = VOL / "analysis" / "ch08_sgp4_vs_numerical.npz"  # inside the volume (review 2026-12-03)
subprocess.run([sys.executable, "-I", str(VOL / "analysis" / "ch08_sgp4_vs_numerical.py"), "--npz", str(tmp)],
               check=True, stdout=subprocess.DEVNULL)
d = np.load(tmp)
t = d["t"] / 86400.0
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
fig, axs = plt.subplots(2, 1, figsize=(6.8, 4.8), sharex=True)
r = d["ric_nodrag"]
axs[0].plot(t, r[:, 1] / 1e3, color="#1f4e79", lw=1.2, label="along-track")
axs[0].plot(t, r[:, 0] / 1e3, color="#c55a11", lw=0.8, label="radial")
axs[0].plot(t, r[:, 2] / 1e3, color="#2e7d32", lw=0.8, label="cross-track")
axs[0].axvspan(0, 1, color="#e8eef5")
axs[0].text(0.05, 3.5, "fit span", fontsize=7.5)
axs[0].set_ylabel("km"); axs[0].set_title("Numerical model without drag (TLE's own drag is negligible)", fontsize=9, loc="left")
axs[0].legend(frameon=False, fontsize=7.5, loc="upper left", bbox_to_anchor=(0.12, 1.0))
r = d["ric_drag"]
axs[1].plot(t, r[:, 1] / 1e3, color="#1f4e79", lw=1.2, label="along-track")
axs[1].plot(t, r[:, 0] / 1e3, color="#c55a11", lw=0.8, label="radial")
axs[1].axvspan(0, 1, color="#e8eef5")
axs[1].set_ylabel("km"); axs[1].set_title("Numerical model with the configured drag (B = 77.9 kg/m², design density)", fontsize=9, loc="left")
axs[1].set_xlabel("Days from 2026-08-20 12:00 UTC"); axs[1].set_xlim(0, 7)
fig.tight_layout()
fig.savefig(VOL / "figures" / "out" / "fig_s5_08_1_sgp4_error.png", dpi=200)
