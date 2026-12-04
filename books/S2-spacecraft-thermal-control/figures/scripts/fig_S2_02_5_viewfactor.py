#!/usr/bin/env python3
"""Figure 2.5: flat-plate Earth view factor against tilt from nadir at 513 km, three regimes.

Closed form from analysis/ch04_viewfactors.json (c2o_core); quadrature points from
analysis/00_baseline_check.json (NUMBERS H2) and ch04 (60 deg). Output: fig_S2_02_5_viewfactor.png.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS, SERIES  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

apply_style()
AN = VOL / "analysis"
OUT = VOL / "figures" / "out"


def save(fig, name):
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight")
    print(p)


e = json.loads((AN / "ch04_viewfactors.json").read_text())["earth"]
h2 = json.loads((AN / "00_baseline_check.json").read_text())["H2_view_factors"]
fig, ax = plt.subplots(figsize=(8, 3.8))
ax.plot(e["curve_theta_deg"], e["curve_F"], color=COLORS["accent"], label="closed form (full / partial / no view)")
ax.plot([0, 45, 60, 90], [h2["F_nadir_numeric"], h2["F_tilt45_numeric"], e["tilt60_quadrature"], h2["F_side_numeric"]], "o",
        color=COLORS["accent_2"], label="numerical quadrature")
ax.axhline(e["sphere"], color=COLORS["grey"], ls=":", lw=1, label=f"orientation average {e['sphere']:.4f}")
for x in (e["full_view_limit_deg"], e["no_view_limit_deg"]):
    ax.axvline(x, color=COLORS["grey"], lw=0.8, ls="--")
ax.text(10, 0.05, "full view\nF = cosθ (R/(R+h))²", fontsize=8)
ax.text(70, 0.6, "partial view", fontsize=8)
ax.text(160, 0.1, "no view", fontsize=8)
ax.set_xlabel("Angle between plate normal and nadir θ (deg)")
ax.set_ylabel("Earth view factor F")
ax.set_xlim(0, 180)
ax.legend(fontsize=8)
save(fig, "fig_S2_02_5_viewfactor")
