#!/usr/bin/env python3
"""Figure 3.3: EOSAT-1 wing temperature around an orbit, two-sided plate model (beta -31.2 deg,
nominal environment) against the swing the simulator reports (-52 ... +63 C, OBC_THERMAL_ANALYSIS.md 8.1).
Data: analysis/ch03_wing_plate.json. Output: figures/out/fig_S2_03_3_wing.png. CC BY 4.0.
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
d = json.loads((AN / "ch03_wing_plate.json").read_text())
u = np.array(d["fig"]["u_deg"])
lit = np.array(d["fig"]["lit"])
fig, ax = plt.subplots(figsize=(8.5, 3.8))
dk = np.where(lit == 0)[0]
ax.axvspan(u[dk[0]], u[dk[-1]], color=COLORS["grey_light"], alpha=0.5, label="eclipse")
ax.plot(u, d["fig"]["T_C"], color=COLORS["accent"], label="two-sided plate, Sun-tracking (this chapter)")
lo, hi = d["sim_reported_wing_swing_C"]
ax.axhline(lo, color=COLORS["accent_2"], ls="--", lw=1)
ax.axhline(hi, color=COLORS["accent_2"], ls="--", lw=1, label=f"simulator reported range {lo:+.0f} ... {hi:+.0f} °C")
ax.set_xlabel("Orbit phase from orbit noon (deg)")
ax.set_ylabel("Wing temperature (°C)")
ax.set_xlim(0, 360)
ax.legend(fontsize=8, loc="lower left")
save(fig, "fig_S2_03_3_wing")
