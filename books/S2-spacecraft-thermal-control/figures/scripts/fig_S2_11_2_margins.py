#!/usr/bin/env python3
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})
def load(n):
    return json.loads((ROOT / "analysis" / n).read_text())
def save(fig, name):
    fig.tight_layout()
    fig.savefig(ROOT / "figures/out" / name, dpi=200, facecolor="white")
"""Fig 11.2: predicted ranges, 10 K uncertainty and AFTs for the battery, OBC and imager."""
c = load("ch11_cases.json")
m = load("ch11_margins.json")
units = [("battery", "Battery (BPX)", (0, 45), (-20, 60)), ("obc", "OBC (iOBC class)", (-25, 65), None),
         ("payload", "Imager (TriScape100)", (-10, 50), (-25, 65))]
cases = ["HOT-OP", "COLD-OP", "SAFE-C", "SURV-ON", "SURV-OFF"]
colors = {"HOT-OP": "#D55E00", "COLD-OP": "#0072B2", "SAFE-C": "#009E73", "SURV-ON": "#56B4E9", "SURV-OFF": "#999999"}
fig, ax = plt.subplots(figsize=(6.6, 3.8))
for k, (u, lab, op, nop) in enumerate(units):
    y0 = k * 1.0
    if nop:
        ax.add_patch(plt.Rectangle((nop[0], y0 - 0.42), nop[1] - nop[0], 0.84, color="0.93", lw=0))
    ax.add_patch(plt.Rectangle((op[0], y0 - 0.42), op[1] - op[0], 0.84, color="#E6F2EA", lw=0))
    for j, cs in enumerate(cases):
        y = y0 - 0.32 + j * 0.16
        lo, hi = c[cs][u]["min"], c[cs][u]["max"]
        ax.plot([lo - 10, hi + 10], [y, y], color=colors[cs], lw=1.0, alpha=0.5)
        ax.plot([lo, hi], [y, y], color=colors[cs], lw=3.2, solid_capstyle="butt")
ax.set_yticks(range(len(units))); ax.set_yticklabels([u[1] for u in units])
for cs in cases:
    ax.plot([], [], color=colors[cs], lw=3, label=cs)
ax.plot([], [], color="0.5", lw=1, label="± 10 K uncertainty")
ax.add_patch(plt.Rectangle((0, 0), 0, 0, color="#E6F2EA", label="operating AFT"))
ax.add_patch(plt.Rectangle((0, 0), 0, 0, color="0.93", label="non-operating AFT"))
ax.set_xlabel("Temperature (°C)"); ax.set_xlim(-45, 75); ax.set_ylim(-0.6, 2.6)
ax.legend(frameon=False, fontsize=7, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.2))
save(fig, "fig_S2_11_2_margins.png")
