#!/usr/bin/env python3
"""Figure 15.2 - PFD in the worst 4 kHz versus elevation, three rungs at NOMINAL 2 W, against RR Table 21-4."""
import json, math
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent
OUT = HERE.parent/"out"; OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
d = json.loads((HERE.parents[1]/"analysis/ch15_pfd.json").read_text())
fig, ax = plt.subplots(figsize=(6.2, 3.7))
cols = {"SAFE": "#1f4e79", "LOW": "#2e7d32", "HIGH": "#6a1b9a"}
for r, s in d["sweep"].items():
    ax.plot([p[0] for p in s], [p[1] for p in s], color=cols[r], lw=1.8, label=f"{r} rung, 2.0 W")
lim = d["limit_sweep"]
ax.plot([p[0] for p in lim], [p[1] for p in lim], color="#c55a11", lw=2.2, ls="--", label="RR Table 21-4 limit")
ax.set_xlabel("Elevation at the Earth's surface (deg)"); ax.set_ylabel("PFD in worst 4 kHz (dBW/m$^2$)")
ax.set_xlim(5, 90); ax.set_ylim(-160, -115); ax.grid(alpha=0.3, lw=0.5); ax.legend(fontsize=8, frameon=False, loc="lower right")
fig.tight_layout(); fig.savefig(OUT/"fig_s8_15_2_pfd.png", dpi=200)
