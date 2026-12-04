#!/usr/bin/env python3
"""Figure 16.1: cause-to-process matrix for the documented failures of Chapter 16.
Data: analysis/ch16_results.json (causes typed from MCO-MIB, MPIAT, GENESIS-MIB, CAIB, HITOMI)."""
import json
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 7})
BASE = pathlib.Path(__file__).resolve().parents[2]
OUT = BASE / "figures" / "out" / "fig_d2_16_1_causes.png"
r = json.load(open(BASE / "analysis" / "ch16_results.json"))
P = r["processes"]; C = r["causes"]
col = {"direct": "#D55E00", "contributing": "#E69F00", "organisational": "#0072B2"}
fig, ax = plt.subplots(figsize=(7.6, 5.6), dpi=200)
for i, (case, cause, cls, procs) in enumerate(C):
    y = len(C) - 1 - i
    import textwrap
    short = "\n".join(textwrap.wrap(f"{case}: {cause}", 70))
    ax.text(-0.6, y, short, ha="right", va="center", fontsize=6.0)
    for p in procs:
        ax.scatter([P.index(p)], [y], s=55, color=col[cls], zorder=3)
for j, p in enumerate(P):
    ax.axvline(j, color="#EEEEEE", lw=0.6, zorder=0)
    ax.text(j, len(C) + 0.1, p, rotation=40, ha="left", va="bottom", fontsize=6.8)
    ax.text(j, -1.2, str(r["per_process"].get(p, 0)), ha="center", fontsize=7, weight="bold")
ax.text(-0.6, -1.2, "causes per process", ha="right", fontsize=6.8, weight="bold")
for k, c in col.items():
    ax.scatter([], [], color=c, s=40, label=f"{k} cause")
ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.2), ncol=3, fontsize=6.8)
ax.set_xlim(-0.6, len(P) - 0.4); ax.set_ylim(-1.6, len(C) + 0.2); ax.axis("off")
fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print(OUT)
