#!/usr/bin/env python3
"""Fig 13.3 -- hand-over sequence: launch team -> integrator -> launch provider -> operations (diagram)."""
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

from matplotlib.patches import FancyBboxPatch
lanes = ["EOSAT-1 launch team", "Integrator / broker", "Launch provider", "Operations team (O1)"]
steps = [
    (0, 0.15, 0.15, "Close-out at L-30:\nRBF out, photos,\nhand-over sign-off"),
    (1, 0.31, 0.15, "Dispenser to\nlaunch vehicle;\nharness checkout"),
    (2, 0.47, 0.11, "Launch;\nseparation\ncommand"),
    (1, 0.595, 0.15, "Deployer door and\nwagon telemetry:\nejection confirmed"),
    (2, 0.595, 0.15, "Separation state\nvector (OPM/OEM)\nand time"),
    (3, 0.755, 0.125, "Pass predictions;\nwide search;\nfirst contact"),
    (3, 0.885, 0.12, "LEOP-001 ...\nhand-over\ncomplete"),
]
fig, ax = plt.subplots(figsize=(7.6, 3.8))
ax.set_axis_off(); ax.set_xlim(0, 1.01); ax.set_ylim(0, 1)
H = 1 / len(lanes)
for i, ln in enumerate(lanes):
    y0 = 1 - (i + 1) * H
    ax.add_patch(plt.Rectangle((0, y0), 1.01, H, color=C["band"] if i % 2 == 0 else "white", zorder=0))
    ax.text(0.005, y0 + H / 2, ln.replace(" ", "\n", 1), fontsize=8, va="center", color=C["grey"], weight="semibold")
centres = []
for lane, x, w, txt in steps:
    y0 = 1 - (lane + 1) * H + 0.03
    ax.add_patch(FancyBboxPatch((x, y0), w, H - 0.08, boxstyle="round,pad=0.004,rounding_size=0.01",
                                fc="white", ec=C["accent"], lw=1.1))
    ax.text(x + w / 2, y0 + (H - 0.08) / 2, txt, ha="center", va="center", fontsize=6.4)
    centres.append((x, x + w, y0 + (H - 0.08) / 2))
def arrow(a, b):
    xa, ya = centres[a][1], centres[a][2]; xb, yb = centres[b][0], centres[b][2]
    ax.annotate("", xy=(xb, yb), xytext=(xa, ya), arrowprops=dict(arrowstyle="-|>", color=C["ink"], lw=0.9))
for a, b in ((0, 1), (1, 2), (2, 3), (2, 4), (3, 5), (4, 5), (5, 6)):
    arrow(a, b)

save(fig, "fig_v2_13_3_handover")
