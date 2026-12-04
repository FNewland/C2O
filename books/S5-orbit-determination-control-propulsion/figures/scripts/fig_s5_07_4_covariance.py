#!/usr/bin/env python3
"""Figure 7.4: covariance analysis for range-only OD of EOSAT-1: consider 1-sigma 3D position at the end of
a 1-day arc and 1-sigma along-track at +24 h against passes per day as stations are added, with the total
including a 20 % density forecast error (analysis/ch07_covariance.py). Output: figures/out/fig_s5_07_4_covariance.png."""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import subprocess, tempfile

VOL = Path(__file__).resolve().parents[2]
tmp = VOL / "analysis" / "ch07_covariance.npz"  # inside the volume (review 2026-12-03)
subprocess.run([sys.executable, "-I", str(VOL / "analysis" / "ch07_covariance.py"), "--npz", str(tmp)], check=True,
               stdout=subprocess.DEVNULL)
rows = np.load(tmp)["rows"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
fig, ax = plt.subplots(figsize=(6.5, 3.9))
ppd = rows[:, 1]
ax.semilogy(ppd, rows[:, 3], "o-", color="#1f4e79", label="3D position at arc end (consider)")
ax.semilogy(ppd, rows[:, 4], "s-", color="#2e7d32", label="Along-track at +24 h, OD only")
ax.semilogy(ppd, rows[:, 5], "^-", color="#c55a11", label="+ 20 % density error, B = 77.9")
ax.semilogy(ppd, rows[:, 6], "v--", color="#c55a11", label="+ 20 % density error, B = 21.3")
ax.axhline(1000, color="#1f1f1f", lw=0.9, ls=":")
ax.text(13, 1150, "X3: 1 km along-track at 24 h", fontsize=7.5)
names = ["SVA", "+TRO", "+INU", "+IQA", "+OHI"]
for x, y, n in zip(ppd, rows[:, 3], names):
    ax.text(x, y * 0.7, n, ha="center", fontsize=7, color="#1f4e79")
ax.set_xlabel("Passes per day (stations added in order)")
ax.set_ylabel("1σ (m)")
ax.set_ylim(1, 5000)
ax.legend(frameon=False, fontsize=7.5, loc="center right")
ax.grid(True, which="both", color="#eeeeee", lw=0.5)
fig.tight_layout()
fig.savefig(VOL / "figures" / "out" / "fig_s5_07_4_covariance.png", dpi=200)
