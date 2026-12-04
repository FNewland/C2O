#!/usr/bin/env python3
"""Fig. 8.2 -- P-V curves of one 16-cell and one 18-cell wing string (EOL, tracked at the worst beta)
at four temperatures, with the battery-clamped bus window (plus diode and harness drops).
Data: analysis/ch05_cell_model.py (EXT-S3-01/02/09)."""
import math, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

VOL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(VOL / "analysis"))
import ch05_cell_model as cm
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
cosb = math.cos(math.radians(30.66))
cols = {-40: "#1f4e79", 0: "#2e7d32", 30: "#b8860b", 65: "#c55a11"}
fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.7), sharey=True)
for ax, N in zip(axs, (16, 18)):
    for T, col in cols.items():
        c = cm.cell_at(T, True)
        c = cm.Cell(c.IL * cosb, c.I0, c.n, c.Rs, c.Rsh, c.T, c.pts)
        v = np.linspace(0, c.pts[1] * 0.999, 300)
        p = np.array([x * c.current(x) for x in v])
        ax.plot(N * v, N * p, color=col, lw=1.4, label=f"{T} °C")
        k = int(np.argmax(p)); ax.plot(N * v[k], N * p[k], "o", color=col, ms=3.5)
    ax.axvspan(24.0 + 0.75, 33.6 + 0.75, color="#e8eef5", zorder=0)
    ax.text(29.2, 1.5, "bus window\n+ 0.75 V drops", ha="center", fontsize=7.5)
    ax.set_title(f"{N}-cell string", fontsize=9); ax.set_xlabel("String voltage (V)")
    ax.set_xlim(0, 62); ax.set_ylim(0, 24); ax.grid(alpha=0.25)
axs[0].set_ylabel("String power (W)"); axs[0].legend(frameon=False, fontsize=7.5, loc="upper left")
fig.tight_layout(); fig.savefig(VOL / "figures/out/fig_s3_08_2_det_point.png", dpi=200, bbox_inches="tight")
