#!/usr/bin/env python3
"""Fig. 8.4 -- weighted scores of the five architecture options, stacked by criterion contribution.
Data: analysis/out/ch08_trade.json."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
d = json.loads((VOL / "analysis/out/ch08_trade.json").read_text())
S = np.array(d["scores"]); W = np.array(d["weights"])
cols = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f"]
names = {"energy": "energy", "mass": "mass", "parts": "part count", "fault_tol": "fault tolerance",
         "user_rails": "user rails", "emc": "EMC"}
fig, ax = plt.subplots(figsize=(7.4, 3.6))
left = np.zeros(len(d["options"]))
for j, c in enumerate(d["criteria"]):
    v = S[:, j] * W[j]
    ax.barh(d["options"], v, left=left, color=cols[j], label=f"{names[c]} ({W[j]:.2f})")
    left += v
for i, tot in enumerate(left):
    ax.text(tot + 0.04, i, f"{tot:.2f}", va="center", fontsize=8)
ax.invert_yaxis(); ax.set_xlim(0, 4.6); ax.set_xlabel("Weighted score (maximum 5)")
ax.legend(frameon=False, fontsize=7, ncol=3, loc="lower center", bbox_to_anchor=(0.45, -0.42))
fig.tight_layout(); fig.savefig(VOL / "figures/out/fig_s3_08_4_trade.png", dpi=200, bbox_inches="tight")
