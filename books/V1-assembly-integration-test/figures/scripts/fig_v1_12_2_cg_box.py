#!/usr/bin/env python3
"""Fig. 12.2 -- CDS 6U CG box in CDS axes with the EOSAT-1 axis mapping and the predicted wet and dry CG
(S1 E-10 layout), plus the CG shift if the propellant sits 40 mm towards -X. Data: analysis/ch12_mass_deploy_align.json."""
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

import json
OUT = HERE.parent / "out" / "fig_v1_12_2_cg_box.png"
R = json.load(open(HERE.parents[1] / "analysis" / "ch12_mass_deploy_align.json"))
def parse(k):
    return [float(x) for x in R[k]["value"].strip("()").split(",")]
wet, dry = parse("G.cg_wet_mm"), parse("G.cg_dry_mm")
shift = R["G.prop_shift_x_mm"]["value"]
fig, axs = plt.subplots(1, 2, figsize=(8.2, 4.0))
# left: CDS X (body Y) vs CDS Y (body X)
ax = axs[0]
ax.add_patch(Rectangle((-45, -20), 90, 40, fc=COLORS["band"], ec=COLORS["accent"]))
ax.plot(wet[1], wet[0], "o", color=COLORS["accent_2"], label="wet CG")
ax.plot(dry[1], dry[0], "s", color=COLORS["accent_3"], label="dry CG")
ax.plot(wet[1], wet[0] + shift, "^", color=COLORS["grey"], label="wet, propellant 40 mm to −X")
ax.set_xlim(-60, 60); ax.set_ylim(-30, 30); ax.set_aspect("equal")
ax.set_xlabel("CDS X = body Y (mm), limit ±45"); ax.set_ylabel("CDS Y = body X (mm), limit ±20")
ax.legend(fontsize=7, loc="lower left")
ax = axs[1]
ax.add_patch(Rectangle((-45, -70), 90, 140, fc=COLORS["band"], ec=COLORS["accent"]))
ax.plot(wet[1], wet[2], "o", color=COLORS["accent_2"]); ax.plot(dry[1], dry[2], "s", color=COLORS["accent_3"])
ax.set_xlim(-60, 60); ax.set_ylim(-85, 85); ax.set_aspect("equal")
ax.set_xlabel("CDS X = body Y (mm)"); ax.set_ylabel("CDS Z = body Z (mm), limit ±70")
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
