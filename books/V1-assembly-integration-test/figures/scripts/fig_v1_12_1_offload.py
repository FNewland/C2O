#!/usr/bin/env python3
"""Fig. 12.1 -- Off-loading rig concept for a two-panel wing (schematic; plan view and side view)."""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle, Polygon
try:
    from c2o_core.plotting import apply_style, COLORS
    apply_style()
except Exception:
    COLORS = {"ink": "#1f1f1f", "accent": "#1f4e79", "accent_2": "#c55a11", "accent_3": "#2e7d32", "accent_4": "#6a1b9a", "grey": "#6e6e6e", "grey_light": "#bdbdbd", "band": "#e8eef5"}

OUT = HERE.parent / "out" / "fig_v1_12_1_offload.png"
fig, ax = plt.subplots(figsize=(8.2, 4.2)); ax.axis("off"); ax.grid(False)
ax.set_xlim(0, 17); ax.set_ylim(0, 8.5)
# side view: overhead rail, trolleys, cables to panel CGs
ax.text(0.3, 8.0, "Side view (hinge axes vertical, panels deploy in a horizontal plane)", fontsize=8.5)
ax.add_patch(Rectangle((1.0, 6.8), 15.0, 0.25, fc=COLORS["grey_light"], ec=COLORS["ink"]))
ax.text(8.5, 7.25, "levelled overhead rail or air-bearing table (level within 0.1°)", ha="center", fontsize=7.5)
ax.add_patch(Rectangle((1.0, 1.0), 2.4, 5.0, fc=COLORS["band"], ec=COLORS["accent"]))
ax.text(2.2, 3.5, "EOSAT-1\n+Y face", ha="center", fontsize=8, color=COLORS["accent"])
for x0, w, lab in ((3.5, 4.2, "panel 1 (0.535 kg)"), (7.8, 4.2, "panel 2 (0.535 kg)")):
    ax.add_patch(Rectangle((x0, 1.6), w, 3.6, fc="white", ec=COLORS["ink"]))
    ax.text(x0 + w / 2, 3.4, lab, ha="center", fontsize=7.5)
    cx = x0 + w / 2
    ax.plot([cx, cx], [5.2, 6.8], color=COLORS["accent_2"], lw=1.2)
    ax.add_patch(Circle((cx, 6.92), 0.18, fc=COLORS["accent_2"], ec=COLORS["ink"]))
for xh in (3.45, 7.75):
    ax.plot([xh, xh], [1.6, 5.2], color=COLORS["accent_3"], lw=3)
ax.text(3.45, 1.1, "hinge 1", ha="center", fontsize=7.5, color=COLORS["accent_3"]); ax.text(7.75, 1.1, "hinge 2", ha="center", fontsize=7.5, color=COLORS["accent_3"])
ax.text(12.6, 5.6, "trolley carries the panel weight\nat its CG; residual friction\nμ ≈ 0.002 → 1.1 mN·m", fontsize=7.5)
ax.text(12.6, 2.6, "Without the rig, gravity about\na horizontal hinge gives\n0.55 N·m, about nine times\nthe 60 mN·m spring of §12.1.4", fontsize=7.5)
ax.text(0.3, 0.3, "Instrumentation: latch microswitches (eps.wing_status 0x0144 bits 0/1), video at ≥ 120 frame/s, hinge angle encoder, burn-wire current.", fontsize=7.5)
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
