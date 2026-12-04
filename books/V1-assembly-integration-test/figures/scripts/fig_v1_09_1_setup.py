#!/usr/bin/env python3
"""Fig. 9.1 -- EOSAT-1 in its dispenser on a slip table: accelerometer map (schematic, no data)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle
try:
    from c2o_core.plotting import apply_style, COLORS
    apply_style()
except Exception:
    COLORS = {"ink": "#1f1f1f", "accent": "#1f4e79", "accent_2": "#c55a11", "accent_3": "#2e7d32", "grey": "#6e6e6e", "grey_light": "#bdbdbd", "band": "#e8eef5"}
OUT = HERE.parent / "out" / "fig_v1_09_1_setup.png"

fig, ax = plt.subplots(figsize=(8.0, 4.6))
ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off"); ax.grid(False)
# shaker body and slip table
ax.add_patch(Rectangle((0.3, 2.0), 2.2, 2.4, fc=COLORS["grey_light"], ec=COLORS["ink"]))
ax.text(1.4, 3.2, "shaker\n(horizontal)", ha="center", va="center", fontsize=8)
ax.add_patch(Rectangle((2.5, 2.9), 1.0, 0.6, fc=COLORS["grey_light"], ec=COLORS["ink"]))
ax.add_patch(Rectangle((3.5, 1.6), 11.5, 0.5, fc=COLORS["band"], ec=COLORS["ink"]))
ax.text(9.2, 1.1, "slip table on oil film (lateral axes); head expander for the vertical axis", ha="center", fontsize=8)
# adapter plate and dispenser
ax.add_patch(Rectangle((5.0, 2.1), 8.5, 0.5, fc="#d9d9d9", ec=COLORS["ink"]))
ax.text(9.25, 2.35, "fixture / adapter plate", ha="center", va="center", fontsize=8)
ax.add_patch(Rectangle((5.6, 2.6), 7.3, 4.6, fc="white", ec=COLORS["ink"], lw=1.6))
ax.text(9.25, 7.45, "dispenser (flight unit or flight-identical test pod)", ha="center", fontsize=8)
ax.add_patch(Rectangle((6.3, 3.1), 5.9, 3.6, fc=COLORS["band"], ec=COLORS["accent"], lw=1.4))
ax.text(9.25, 4.6, "EOSAT-1 (stowed, unpowered,\nRBF pin out, switches depressed)", ha="center", fontsize=8, color=COLORS["accent"])
# accelerometers
def acc(x, y, lab, col, dx=0.0, dy=0.45):
    ax.add_patch(Circle((x, y), 0.18, fc=col, ec=COLORS["ink"]))
    ax.text(x + dx, y + dy, lab, ha="center", fontsize=7.5)
acc(5.3, 2.35, "C1", COLORS["accent_2"], dx=-0.55, dy=-0.1)
acc(13.2, 2.35, "C2", COLORS["accent_2"], dx=0.6, dy=-0.1)
acc(7.0, 3.5, "R1 imager\nbracket", COLORS["accent_3"], dy=0.35)
acc(11.3, 3.5, "R2 prop\nmodule", COLORS["accent_3"], dy=0.35)
acc(9.25, 6.5, "R3 +Z deck\n(star trackers)", COLORS["accent_3"], dy=-0.95)
acc(12.5, 6.6, "D1 dispenser\nwall", COLORS["grey"], dx=1.3, dy=-0.2)
# axes triad
ax.add_patch(FancyArrowPatch((0.8, 6.3), (2.3, 6.3), arrowstyle="-|>", mutation_scale=12, color=COLORS["ink"]))
ax.add_patch(FancyArrowPatch((0.8, 6.3), (0.8, 7.8), arrowstyle="-|>", mutation_scale=12, color=COLORS["ink"]))
ax.text(2.4, 6.2, "excitation axis\n(one of three)", fontsize=7.5)
ax.text(0.9, 7.9, "vertical", fontsize=7.5)
# legend
ax.text(13.7, 8.3, "control (averaged)", color=COLORS["accent_2"], fontsize=8)
ax.text(13.7, 7.9, "response (spacecraft)", color=COLORS["accent_3"], fontsize=8)
ax.text(13.7, 7.5, "response (dispenser)", color=COLORS["grey"], fontsize=8)
ax.text(0.3, 0.4, "Monitors outside the shaker: deployment-switch and RBF loop continuity (power inhibit), RF detector at the pod (no emission).", fontsize=7.5)
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
