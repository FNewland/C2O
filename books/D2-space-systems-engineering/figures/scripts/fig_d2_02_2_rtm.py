#!/usr/bin/env python3
"""Figure 2.2: verification-method coverage of the EOSAT-1 seed set by requirement level
(counts of method assignments; a requirement with two methods counts twice; '-' = none)."""
import pathlib, sys
import numpy as np
VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src")); sys.path.insert(0, str(VOL / "analysis"))
from c2o_core.plotting import apply_style, COLORS
import ch02_requirements_metrics as rq
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
apply_style()
M = rq.metrics()
L = ["MR", "SR", "SSR", "IR", "OR"]; Mth = ["A", "T", "I", "R", "D", "-"]
grid = np.array([[M["matrix"].get((l, m), 0) for m in Mth] for l in L])
cmap = LinearSegmentedColormap.from_list("b", ["#ffffff", COLORS["accent"]])
fig, ax = plt.subplots(figsize=(5.2, 3.8))
ax.imshow(grid, cmap=cmap, vmin=0, vmax=grid.max())
for i in range(len(L)):
    for j in range(len(Mth)):
        v = grid[i, j]
        ax.text(j, i, str(v) if v else "", ha="center", va="center", fontsize=10,
                color="white" if v > grid.max() * 0.55 else COLORS["ink"])
ax.set_xticks(range(len(Mth))); ax.set_xticklabels(["A", "T", "I", "R", "D", "none"])
ax.set_yticks(range(len(L))); ax.set_yticklabels([f"{l} ({M['levels'][l]})" for l in L])
ax.grid(False)
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
ax.set_xlabel("Verification method (A analysis, T test, I inspection, R review of design, D demonstration)", fontsize=8)
fig.savefig(VOL / "figures/out/fig_d2_02_2_rtm.png", dpi=200, bbox_inches="tight")
print("wrote fig_d2_02_2_rtm.png")
