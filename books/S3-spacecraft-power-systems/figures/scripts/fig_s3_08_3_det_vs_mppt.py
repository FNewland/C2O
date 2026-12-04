#!/usr/bin/env python3
"""Fig. 8.3 -- delivered power per wing string over one orbit (worst beta, EOL): buck MPPT (18 cells)
and DET (18 and 16 cells), with the wing temperature from the simulator's thermal network.
Data: analysis/out/ch08_det_vs_mppt.json."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "figure.facecolor": "white"})
d = json.loads((VOL / "analysis/out/ch08_det_vs_mppt.json").read_text())
t = np.array(d["trace"]["t_min"]); tr = d["trace"]
fig, ax = plt.subplots(figsize=(7.2, 3.8))
ax.plot(t, tr["mppt_EOL"], color="#1f4e79", lw=1.5, label="buck MPPT, 18 cells (η 0.97)")
ax.plot(t, tr["det18_EOL"], color="#c55a11", lw=1.3, ls="--", label="DET, 18 cells")
ax.plot(t, np.array(tr["det_best_EOL"]) * 18 / d["N_best"]["EOL"], color="#2e7d32", lw=1.3, ls=":",
        label=f"DET, {d['N_best']['EOL']} cells, scaled to 18-cell area")
ax.set_xlabel("Time in orbit (min)"); ax.set_ylabel("Delivered power per string (W)"); ax.set_ylim(0, 22)
ax.grid(alpha=0.25); ax.spines["right"].set_visible(True)
a2 = ax.twinx(); a2.plot(t, tr["Tw"], color="#6e6e6e", lw=0.9); a2.set_ylabel("Wing temperature (°C)", color="#6e6e6e")
a2.set_ylim(-60, 120)
ax.legend(frameon=False, fontsize=7.5, loc="lower center")
fig.tight_layout(); fig.savefig(VOL / "figures/out/fig_s3_08_3_det_vs_mppt.png", dpi=200, bbox_inches="tight")
