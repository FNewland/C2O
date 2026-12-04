#!/usr/bin/env python3
"""Fig 12.1 -- EOSAT-1 launch campaign Gantt from X7 (data: analysis/ch12_results.json)."""
import json, math, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
AN = VOL / "analysis"
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS as C
apply_style()
def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")

R = json.loads((AN / "ch12_results.json").read_text())
tasks, ms = R["_tasks"], R["_milestones"]
own_col = {"EOSAT-1 team": C["accent"], "EOSAT-1 team / freight": C["accent"],
           "EOSAT-1 team + integrator": C["accent_3"], "integrator + launch provider": C["accent_2"],
           "launch provider": C["grey"]}
fig, ax = plt.subplots(figsize=(7.4, 3.9))
for i, (name, s, e, own) in enumerate(tasks):
    y = len(tasks) - i
    ax.barh(y, e - s if e > s else 1, left=s, height=0.55, color=own_col[own], edgecolor="none")
    ax.text(-69, y, name, ha="right", va="center", fontsize=8.5)
for k, (name, d) in enumerate(ms):
    ax.axvline(d, color=C["accent_4"], lw=0.9, ls="--")
    ax.text(-43.5, len(tasks) + 1.25 - 0.42 * k, f"L{d}: {name}", fontsize=7.5, color=C["accent_4"], va="center")
ax.axvline(0, color=C["ink"], lw=1.2)
ax.text(0.5, 0.35, "L-0", fontsize=8)
ax.set_xlim(-68, 2); ax.set_ylim(0.3, len(tasks) + 1.6)
ax.set_yticks([]); ax.set_xlabel("Days relative to launch")
ax.grid(axis="y", visible=False)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=C["accent"], label="EOSAT-1 team"),
                   Patch(color=C["accent_3"], label="team with integrator"),
                   Patch(color=C["accent_2"], label="integrator and launch provider"),
                   Patch(color=C["grey"], label="launch provider")],
          loc="lower left", fontsize=7.5, ncol=2)
save(fig, "fig_v2_12_1_campaign_gantt")
