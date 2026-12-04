#!/usr/bin/env python3
"""Figure 13.2: the MIL / SIL / PIL / HIL ladder: what is real at each rung and
what each rung can prove (synthetic schematic, Chapter 13 text)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; VOL = HERE.parents[1]; REPO = HERE.parents[3]
sys.path.insert(0, str(REPO/"tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

apply_style()
rungs = ["MIL", "SIL", "PIL", "HIL", "Flight"]
cols = ["Algorithm", "Flight\ncode", "Flight\nprocessor", "Unit\nhardware", "Real\nenvironment"]
real = [[1, 0, 0, 0, 0], [1, 1, 0, 0, 0], [1, 1, 1, 0, 0], [1, 1, 1, 1, 0], [1, 1, 1, 1, 1]]
proves = ["control law and estimator\nmeet budgets in a model",
          "the generated or written code\nbehaves as the model",
          "timing, word length, memory\nand scheduling on the OBC",
          "interfaces, polarity, latency\nwith real units in the loop",
          "in-orbit performance\n(commissioning, Chapter 15)"]
fig, ax = plt.subplots(figsize=(7.2, 3.6)); ax.axis("off")
ax.set_xlim(-1.4, 9.4); ax.set_ylim(-0.6, 5.6)
for j, c in enumerate(cols):
    ax.text(j*1.05+0.5, 5.25, c, ha="center", va="bottom", fontsize=7.4, rotation=0, weight="semibold")
for i, r in enumerate(rungs):
    y = 4.2 - i*1.0
    ax.text(-0.9, y+0.4, r, ha="center", va="center", fontsize=9.5, weight="semibold")
    for j in range(5):
        fc = COLORS["accent"] if real[i][j] else COLORS["band"]
        ax.add_patch(Rectangle((j*1.05, y), 1.0, 0.8, fc=fc, ec=COLORS["white"], lw=1.2))
        ax.text(j*1.05+0.5, y+0.4, "real" if real[i][j] else "model", ha="center", va="center",
                fontsize=7, color="white" if real[i][j] else COLORS["grey"])
    ax.text(5.45, y+0.4, proves[i], ha="left", va="center", fontsize=7.3)
ax.text(7.4, 5.25, "what the rung can prove", ha="center", va="bottom", fontsize=7.4, weight="semibold")
fig.tight_layout()
out = VOL/"figures/out/fig_S4_13_2_xil.png"; fig.savefig(out, dpi=200); print(out)
