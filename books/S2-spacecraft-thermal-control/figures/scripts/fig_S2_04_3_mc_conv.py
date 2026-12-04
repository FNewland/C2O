#!/usr/bin/env python3
"""Figure 4.3: Monte Carlo convergence for perpendicular unit squares with a common edge against the
closed form (F = 0.2000). Data: analysis/ch04_viewfactors.json. Output: fig_S2_04_3_mc_conv.png.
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
d = json.loads((AN / "ch04_viewfactors.json").read_text())["mc_convergence"]
N = np.array([r["N"] for r in d["rows"]])
fig, ax = plt.subplots(figsize=(7, 4))
ax.loglog(N, [r["rms_err"] for r in d["rows"]], "o-", color=COLORS["accent"], label="RMS error over repeated runs")
ax.loglog(N, [r["se_theory"] for r in d["rows"]], "--", color=COLORS["accent_2"], label="√(F(1-F)/N)")
ax.axhline(0.005 / 1.96, color=COLORS["grey"], ls=":", lw=1, label="±0.005 at 95 %")
ax.set_xlabel("Rays N")
ax.set_ylabel("Error in F")
ax.legend(fontsize=8)
save(fig, "fig_S2_04_3_mc_conv")
