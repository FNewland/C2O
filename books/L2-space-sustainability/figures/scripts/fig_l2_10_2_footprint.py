#!/usr/bin/env python3
"""Fig 10.1 -- EOSAT-1 area-time product (tumbling collision area 0.214 m2) for four
end-of-life options, mean and solar-minimum activity; active phase shaded.
Data: analysis/ch10_footprint.out.json (F1)."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "figures" / "out" / "fig_l2_10_2_footprint.png"
R = json.load(open(ROOT / "analysis" / "ch10_footprint.out.json"))["results"]["F1_F2"]
A = R["ATP_A0p214_m2yr"]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8.5, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
opts = [("natural decay", "natural"), ("NOM-014\nperigee 390 km", "p390"),
        ("perigee 300 km", "p300"), ("2.2 m² drag sail\n(area counted)", "sail_counted")]
x = np.arange(len(opts)); w = 0.36
active = 0.214 * 2.0
fig, ax = plt.subplots(figsize=(6.6, 3.5))
for j, (s, c, lab) in enumerate((("mean", "#1f4e79", "mean activity"), ("solmin", "#c55a11", "solar minimum"))):
    v = [A[f"{k}_{s}"] for _, k in opts]
    ax.bar(x + (j - 0.5) * w, v, w, color=c, alpha=0.85, label=lab)
    for xi, vi in zip(x, v):
        ax.text(xi + (j - 0.5) * w, vi + 0.05, f"{vi:.2f}", ha="center", fontsize=7)
ax.axhline(active, color="k", lw=0.8, ls=":")
ax.text(3.55, active + 0.06, "active phase\n(2 yr) alone", fontsize=7, ha="right")
ax.set_xticks(x); ax.set_xticklabels([o[0] for o in opts])
ax.set_ylabel("area-time product (m²·yr)"); ax.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
