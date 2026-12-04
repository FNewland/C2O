#!/usr/bin/env python3
"""Fig 14.1 -- who is liable for what at each stage, and which insurance answers (diagram)."""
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
cols = ["Pre-launch\n(build, ship, integrate)", "Launch\n(lift-off to separation)", "In orbit\n(separation to disposal)"]
rows = [
    ("Damage to own\nspacecraft", ["owner's property cover\n(pre-launch insurance)",
                                   "launch insurance (optional);\ncross-waiver: no claim on\nprovider or co-passengers",
                                   "in-orbit insurance\n(optional), or the\nowner carries the risk"]),
    ("Damage to other\nparties' property\nor space objects", ["site and campaign\nliability terms of the\nlaunch agreement",
                                                             "inter-party cross-waivers\nin the launch agreement", "damage to another space\nobject: fault-based between\nStates (Liability Conv. Art. III)"]),
    ("Damage to third\nparties on Earth\nor in the air", ["general liability", "launching State absolutely\nliable (Art. II); provider's\nthird-party insurance",
                                                          "launching State absolutely\nliable on the surface;\nnational licence may require cover"]),
]
fig, ax = plt.subplots(figsize=(7.6, 4.4))
ax.set_axis_off(); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
x0, w, hh = 0.25, 0.25, 0.24
for j, c in enumerate(cols):
    ax.text(x0 + j * w + w / 2, 0.95, c, ha="center", va="center", fontsize=8.2, weight="semibold")
for i, (rl, cells) in enumerate(rows):
    y = 0.85 - (i + 1) * hh - i * 0.02
    ax.text(0.0, y + hh / 2, rl, ha="left", va="center", fontsize=8, weight="semibold")
    for j, txt in enumerate(cells):
        fc = [C["band"], "white", C["band_2"]][i]
        ax.add_patch(FancyBboxPatch((x0 + j * w + 0.006, y), w - 0.012, hh,
                                    boxstyle="round,pad=0.003,rounding_size=0.01", fc=fc, ec=C["grey_light"]))
        ax.text(x0 + j * w + w / 2, y + hh / 2, txt, ha="center", va="center", fontsize=6.8)
save(fig, "fig_v2_14_1_liability")
