#!/usr/bin/env python3
"""Figure 14.2: gravity torque on a 12.0 kg air-bearing test article against
centre-of-mass offset, with the EOSAT-1 wheel torque limit and orbital
disturbance level (data: aocs.yaml; NUMBERS H3; analysis/ch14_unit_and_bench.py)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; VOL = HERE.parents[1]; REPO = HERE.parents[3]
sys.path.insert(0, str(REPO/"tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt
import numpy as np

apply_style()
M, g = 12.0, 9.80665
d = np.logspace(-9, -3, 200)
T = M*g*d
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.loglog(d*1e6, T, color=COLORS["accent"], label="gravity torque m g d")
for val, lab, col in ((2e-3, "wheel torque limit 2 mN m", COLORS["accent_2"]),
                      (0.648e-6, "orbital RSS disturbance 0.65 µN m", COLORS["accent_3"])):
    ax.axhline(val, color=col, ls="--", lw=1.1)
    dd = val/(M*g)*1e6
    ax.axvline(dd, color=col, ls=":", lw=0.9)
    ax.text(1.3e-3, val*1.35, f"{lab}: d = {dd:.3g} µm", fontsize=7.5, color=col)
ax.set_xlabel("centre-of-mass offset from the bearing centre, d (µm)"); ax.set_ylabel("torque (N m)")
ax.set_xlim(1e-3, 1e3)
fig.tight_layout()
out = VOL/"figures/out/fig_S4_14_2_airbearing.png"; fig.savefig(out, dpi=200); print(out)
