#!/usr/bin/env python3
"""Fig 14.2 -- EOSAT-1 authorisation timeline against launch (data: analysis/ch14_results.json, X7, X10)."""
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

R = json.loads((AN / "ch14_results.json").read_text())
S = R["_schedule"]
fig, ax = plt.subplots(figsize=(7.6, 3.9))
for i, (item, day, basis) in enumerate(S):
    y = len(S) - i
    assumed = "ASSUMPTION" in basis
    col = C["grey"] if assumed else C["accent"]
    ax.plot([day], [y], "o", color=col, ms=6, mfc="white" if assumed else col)
    ax.text(day + (8 if day < 30 else -8), y, item, fontsize=7.6, va="center",
            ha="left" if day < 30 else "right")
ax.axvline(0, color=C["ink"], lw=1.2); ax.text(3, len(S) + 0.55, "launch", fontsize=8)
ax.axvspan(-60, -30, color=C["band_2"], zorder=0); ax.text(-62, len(S) + 0.55, "campaign (X7)", fontsize=7.5, ha="right")
ax.set_xlim(-500, 120); ax.set_ylim(0, len(S) + 1)
ax.set_yticks([]); ax.set_xlabel("Days relative to launch (filled: set by a regulation or guide; open: assumed)")
ax.grid(axis="y", visible=False)
save(fig, "fig_v2_14_2_authorisation_timeline")
