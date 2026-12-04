#!/usr/bin/env python3
"""Figure 13.3: Monte Carlo distribution of FINE_POINT pointing error, 299 runs
(data: analysis/out/ch13_fine_mc.csv from analysis/ch13_sim_fine_montecarlo.py)."""
import csv, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; VOL = HERE.parents[1]; REPO = HERE.parents[3]
sys.path.insert(0, str(REPO/"tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt
import numpy as np

apply_style()
rows = [r for r in csv.DictReader((VOL/"analysis/out/ch13_fine_mc.csv").open()) if r["ok"] == "1"]
mean = np.array([float(r["mean"]) for r in rows]); mx = np.array([float(r["mx"]) for r in rows])
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.3))
bins = np.linspace(0, max(0.055, mx.max()*1.05), 40)
a1.hist(mean, bins=bins, color=COLORS["accent"], alpha=0.85, label="per-run mean")
a1.hist(mx, bins=bins, color=COLORS["accent_2"], alpha=0.6, label="per-run maximum")
a1.axvline(0.05, color=COLORS["ink"], ls="--", lw=1); a1.text(0.0505, a1.get_ylim()[1]*0.9, "capture\ngate", fontsize=7)
a1.set_xlabel("true pointing error over 300 s (°)"); a1.set_ylabel("runs"); a1.legend(loc="upper center")
srt = np.sort(mx); F = np.arange(1, srt.size+1)/srt.size
a2.step(srt, F, where="post", color=COLORS["accent_2"])
a2.axhline(0.99, color=COLORS["grey"], lw=0.8, ls=":"); a2.text(srt.min(), 0.965, "0.99", fontsize=7, color=COLORS["grey"])
a2.axvline(srt[-1], color=COLORS["accent_2"], lw=0.8, ls=":")
a2.set_xlabel("per-run maximum error (°)"); a2.set_ylabel("empirical CDF"); a2.set_ylim(0, 1.02)
fig.tight_layout()
out = VOL/"figures/out/fig_S4_13_3_mc.png"; fig.savefig(out, dpi=200); print(out)
