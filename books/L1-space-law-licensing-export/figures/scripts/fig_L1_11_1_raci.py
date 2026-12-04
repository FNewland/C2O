#!/usr/bin/env python3
"""Figure 11.1 -- RACI chart for EOSAT-1's recurring compliance tasks. Data: the RACI table in
analysis/ch11_compliance.py (checked there: one A and at least one R per task).
Output: figures/out/fig_L1_11_1_raci.png"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

VOL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(VOL / "analysis"))
from ch11_compliance import RACI, ROLES  # noqa: E402

OUT = VOL / "figures" / "out" / "fig_L1_11_1_raci.png"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})
colour = {"R": "#2171b5", "A": "#08306b", "C": "#9ecae1", "I": "#deebf7", "-": "white"}
txt = {"R": "white", "A": "white", "C": "#1a1a1a", "I": "#1a1a1a", "-": "#1a1a1a"}
names = {"PI": "Principal\ninvestigator", "CE": "Compliance\nengineer", "SE": "Systems\nengineer",
         "SL": "Subsystem\nleads", "OPS": "Operations\nlead", "ECO": "Export control\noffice", "Legal": "Legal\ncounsel"}
tasks = list(RACI)
fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=200)
for i, t in enumerate(tasks):
    for j, r in enumerate(ROLES):
        v = RACI[t][r]
        y = len(tasks) - 1 - i
        ax.add_patch(plt.Rectangle((j, y), 1, 1, fc=colour[v], ec="#cccccc", lw=0.6))
        if v != "-":
            ax.text(j + 0.5, y + 0.5, v, ha="center", va="center", color=txt[v], fontweight="bold")
ax.set_xlim(0, len(ROLES)); ax.set_ylim(0, len(tasks))
ax.set_xticks([j + 0.5 for j in range(len(ROLES))]); ax.set_xticklabels([names[r] for r in ROLES], fontsize=7.4)
ax.xaxis.tick_top()
ax.set_yticks([len(tasks) - 0.5 - i for i in range(len(tasks))]); ax.set_yticklabels(tasks)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.text(0, -0.6, "R responsible   A accountable (one per task)   C consulted   I informed", fontsize=7.4, color="#444444")
fig.tight_layout()
fig.savefig(OUT, dpi=200, facecolor="white")
print(OUT)
