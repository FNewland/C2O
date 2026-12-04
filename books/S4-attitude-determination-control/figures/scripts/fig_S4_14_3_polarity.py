#!/usr/bin/env python3
"""Figure 14.3: end-to-end polarity test flow for the EOSAT-1 AOCS (schematic;
expected signs from analysis/ch14_unit_and_bench.py)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; VOL = HERE.parents[1]; REPO = HERE.parents[3]
sys.path.insert(0, str(REPO/"tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

apply_style()
fig, ax = plt.subplots(figsize=(7.2, 4.0)); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
steps = [("1  Magnetometer", "cage field +X, +Y, +Z in turn\nexpect mag_x/y/z positive"),
         ("2  Gyros", "rate table +X, +Y, +Z\nexpect +roll, +pitch, +yaw rate"),
         ("3  Sun sensors", "lamp on each face normal\nexpect only that head lit"),
         ("4  Star trackers", "stimulator or sky: rotate +Z\nexpect q change about +Z"),
         ("5  Rods", "cage +Z, command +X dipole\nexpect torque -Y (m × B)"),
         ("6  Wheels", "spin RW1 up (+)\nexpect body reaction -a1"),
         ("7  Closed loop", "offset on the air bearing\nexpect the error to shrink")]
for i, (t, b) in enumerate(steps):
    col = i % 4; row = i // 4
    x = 0.15 + col*2.48; y = 3.3 - row*2.6
    ax.add_patch(FancyBboxPatch((x, y), 2.2, 2.0, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=COLORS["band"] if i < 4 else COLORS["band_2"], ec=COLORS["ink"], lw=0.9))
    ax.text(x+1.1, y+1.78, t, ha="center", va="top", fontsize=8.6, weight="semibold")
    ax.text(x+1.1, y+1.2, b, ha="center", va="top", fontsize=7.0, linespacing=1.3)
    if i < 6 and col < 3:
        ax.annotate("", (x+2.45, y+1.0), (x+2.2, y+1.0), arrowprops=dict(arrowstyle="-|>", lw=1))
ax.annotate("", (1.25, 2.72), (8.7, 3.28), arrowprops=dict(arrowstyle="-|>", lw=0.9, color=COLORS["grey"], connectionstyle="arc3,rad=0.0"))
ax.text(5.0, 0.15, "sensors first (they judge the actuators), then actuators, then the closed loop",
        ha="center", fontsize=7.5, color=COLORS["grey"])
fig.tight_layout()
out = VOL/"figures/out/fig_S4_14_3_polarity.png"; fig.savefig(out, dpi=200); print(out)
