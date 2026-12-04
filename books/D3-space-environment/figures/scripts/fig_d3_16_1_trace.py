#!/usr/bin/env python3
"""Figure 16.1: traceability of the EOSAT-1 environment specification: environments (left,
with the number of Appendix D lines each contributes) linked to the owner volumes of the
resulting requirements (right), line width proportional to the number of lines.
Data: analysis/ch16_spec_table.out.json (run analysis/ch16_spec_table.py first)."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL.parents[1] / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as P
import matplotlib.pyplot as plt

o = json.loads((VOL / "analysis" / "ch16_spec_table.out.json").read_text())
envs = list(o["env_counts"].keys())
owners = [k for k in ["all", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "D4", "P1", "V1", "L1", "L2", "O1"] if k in o["owner_counts"]]
P.apply_style()
fig, ax = plt.subplots(figsize=(6.6, 5.2))
ax.axis("off")
yl = {e: 1 - i / (len(envs) - 1) for i, e in enumerate(envs)}
yr = {w: 1 - i / (len(owners) - 1) for i, w in enumerate(owners)}
for link, n in o["links"].items():
    e, w = link.split("->")
    if w not in yr:
        continue
    ax.plot([0.32, 0.72], [yl[e], yr[w]], color=P.COLORS["accent"], alpha=0.35, lw=0.8 + 1.2 * n)
for e in envs:
    ax.text(0.30, yl[e], f"{e} ({o['env_counts'][e]})", ha="right", va="center", fontsize=8.5)
for w in owners:
    ax.text(0.74, yr[w], f"{w} ({o['owner_counts'][w]})", ha="left", va="center", fontsize=8.5)
ax.text(0.30, 1.07, "Environment (lines)", ha="right", fontsize=9, weight="bold")
ax.text(0.74, 1.07, "Owner volume (lines)", ha="left", fontsize=9, weight="bold")
ax.set_xlim(0, 1); ax.set_ylim(-0.05, 1.1)
print(P.save(fig, "fig_d3_16_1_trace", VOL / "figures" / "out", strict=False))
