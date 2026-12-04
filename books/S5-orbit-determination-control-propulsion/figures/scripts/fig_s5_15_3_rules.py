"""Figure 15.3: EOSAT-1 disposal timeline against the 5-year (FCC, ISED) and 25-year (IADC upper bound) rules. Schematic with the chapter's numbers (analysis/ch15_disposal.py)."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
sys.path.insert(0, str(VOL / "analysis"))
import numpy as np
import matplotlib.pyplot as plt
from c2o_core.plotting import apply_style, save, COLORS
apply_style()
OUT = VOL / "figures" / "out"
def J(name):
    return json.loads((VOL / "analysis" / f"{name}_out.json").read_text())
fig, ax = plt.subplots(figsize=(7.6, 2.8)); ax.grid(False)
for s in ("left", "top", "right"): ax.spines[s].set_visible(False)
ax.set_yticks([])
ax.axvspan(0, 2, color=COLORS["band"]); ax.text(1, 2.0, "active\nphase\n2 years", ha="center", va="top", fontsize=8)
ax.axvspan(2, 2.05, color=COLORS["accent_2"]); ax.text(2.3, 1.85, "disposal burns, depletion,\npassivation = end of mission", fontsize=8, color=COLORS["accent_2"])
ax.plot([2, 7], [0.9, 0.9], color=COLORS["accent_3"], lw=3); ax.text(7.6, 0.86, "FCC / ISED: re-entry within 5 years of end of mission", ha="left", fontsize=8, color=COLORS["accent_3"])
ax.plot([2, 3.46], [0.6, 0.6], color=COLORS["accent"], lw=6); ax.text(7.6, 0.56, "residual life 513 x 390 km, exponential mean: 1.46 yr", fontsize=8, color=COLORS["accent"])
ax.plot([2, 6.18], [0.38, 0.38], color=COLORS["accent"], lw=3); ax.text(7.6, 0.34, "exponential 0.35 x mean (configuration's solar minimum): 4.18 yr", fontsize=8, color=COLORS["accent"])
ax.plot([2, 7.20], [0.16, 0.16], color=COLORS["accent_4"], lw=2, ls="--"); ax.text(7.6, 0.12, "NRLMSIS 2.1, weak cycle 26 from 2028.6: 5.20 yr (S5-DR-12)", fontsize=8, color=COLORS["accent_4"])
ax.annotate("", (27, 1.3), (2, 1.3), arrowprops=dict(arrowstyle="-|>", color=COLORS["grey"])); ax.text(17, 1.38, "IADC: at most 25 years, as short as practicable", ha="center", fontsize=8, color=COLORS["grey"])
ax.set_xlim(0, 28); ax.set_ylim(0, 2.2); ax.set_xlabel("years from start of operations")
save(fig, "fig_s5_15_3_rules", OUT, strict=False)
