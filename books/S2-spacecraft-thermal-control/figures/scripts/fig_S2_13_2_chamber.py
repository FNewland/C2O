#!/usr/bin/env python3
"""Figure 13.2: schematic of a 6U thermal-balance set-up: LN2 shroud, absorbed-flux heaters on the
faces, mounting plate on isolating feet, zero-Q guard on the harness. Schematic, no data. CC BY 4.0.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

apply_style()
A = VOL / "analysis"
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)

from matplotlib.patches import Rectangle, FancyBboxPatch  # noqa: E402

fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
ax.add_patch(FancyBboxPatch((0.4, 0.4), 9.2, 6.2, boxstyle="round,pad=0.05", fc="white",
                            ec=COLORS["ink"], lw=1.6))
ax.add_patch(FancyBboxPatch((0.8, 0.8), 8.4, 5.4, boxstyle="round,pad=0.05", fc=COLORS["band"],
                            ec=COLORS["accent"], lw=1.2, ls="--"))
ax.text(5, 6.35, "vacuum chamber, < 1.33e-3 Pa", ha="center", fontsize=9)
ax.text(5, 5.9, "black LN2 shroud (about 100 K)", ha="center", fontsize=9, color=COLORS["accent"])
ax.add_patch(Rectangle((3.6, 2.2), 2.8, 2.6, fc="#f4f4f4", ec=COLORS["ink"], lw=1.4))
ax.text(5, 3.5, "6U article\n(wings stowed)\n14 thermocouples", ha="center", va="center", fontsize=8.5)
for (x, y, w, h, lab) in ((3.45, 2.2, 0.12, 2.6, "-X"), (6.43, 2.2, 0.12, 2.6, "+X"),
                          (3.6, 4.83, 2.8, 0.12, "+Z")):
    ax.add_patch(Rectangle((x, y), w, h, fc=COLORS["accent_2"], ec="none"))
ax.text(3.2, 3.5, "face heater\n(absorbed flux)", ha="right", va="center", fontsize=8, color=COLORS["accent_2"])
ax.text(5, 5.15, "face heaters on every body face", ha="center", fontsize=8, color=COLORS["accent_2"])
ax.add_patch(Rectangle((3.2, 1.7), 3.6, 0.35, fc=COLORS["grey_light"], ec=COLORS["ink"]))
ax.text(6.95, 1.87, "controlled plate\n(TVAC drive;\nisolated for TB)", va="center", fontsize=7.5)
for x in (3.5, 6.5):
    ax.add_patch(Rectangle((x - 0.08, 1.0), 0.16, 0.7, fc=COLORS["grey"], ec="none"))
ax.text(2.1, 1.25, "G10 / Ti feet", fontsize=8, ha="center")
ax.plot([6.4, 8.6, 8.6], [2.6, 2.6, 0.6], color=COLORS["ink"], lw=1.2)
ax.add_patch(Rectangle((7.6, 2.5), 0.4, 0.2, fc=COLORS["accent_3"], ec="none"))
ax.text(7.8, 2.85, "zero-Q guard heater\non the harness", ha="center", fontsize=8, color=COLORS["accent_3"])
ax.text(8.75, 0.95, "feed-through", fontsize=8)
fig.savefig(OUT / "fig_S2_13_2_chamber.png", dpi=200, bbox_inches="tight")
print(OUT / "fig_S2_13_2_chamber.png")
