#!/usr/bin/env python3
"""Fig 9.1 -- EOSAT-1 tank pressure against tank temperature for four propellant
loads (all pressurised to 22.0 bar at 20 degC), with the X3 hot case, the SpaceX
rideshare hot conductive boundary, the arm interlock and the MCS red limit.
Model and inputs: analysis/ch09_pressure.py (p_tank)."""
import importlib.util
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
spec = importlib.util.spec_from_file_location("ch09", VOL / "analysis/ch09_pressure.py")
ch09 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ch09)
apply_style()

T = np.linspace(10, 75, 300)
fig, ax = plt.subplots(figsize=(7.2, 4.3))
for m, c in zip((0.30, 0.35, 0.40, 0.45), (COLORS["grey_light"], COLORS["grey"], COLORS["accent"], COLORS["accent_2"])):
    p = [ch09.p_tank(273.15 + t, m=m) / 1e5 for t in T]
    ax.plot(T, p, color=c, lw=2.2 if m == 0.40 else 1.3,
            label=f"{m:.2f} kg load" + (" (EOSAT-1)" if m == 0.40 else ""))
ax.axhline(24.0, color=COLORS["accent_3"], ls="--", lw=1)
ax.text(11, 24.08, "arm interlock / MCS yellow 24.0 bar", fontsize=8, color=COLORS["accent_3"], va="bottom")
ax.axhline(26.0, color=COLORS["accent_4"], ls="--", lw=1)
ax.text(11, 26.08, "MCS red 26.0 bar", fontsize=8, color=COLORS["accent_4"], va="bottom")
for x, lab in ((30, "ground max\n30 °C"), (50, "X3 hot case\n50 °C"), (69, "RPUG hot\nboundary 69 °C")):
    ax.axvline(x, color=COLORS["ink"], lw=0.8, ls=":")
    ax.text(x - 0.6, 28.1, lab, fontsize=7.5, ha="right", va="top")
pm = ch09.p_tank(323.15) / 1e5
ax.plot([50], [pm], "o", color=COLORS["accent"], ms=6)
ax.annotate(f"MEOP {pm:.2f} bar", (50, pm), xytext=(38, 25.6), fontsize=8.5,
            arrowprops=dict(arrowstyle="-", color=COLORS["ink"], lw=0.7))
p69 = ch09.p_tank(342.15) / 1e5
ax.plot([69], [p69], "s", color=COLORS["accent"], ms=5)
ax.annotate(f"{p69:.2f} bar", (69, p69), xytext=(70.5, 25.0), fontsize=8.5,
            arrowprops=dict(arrowstyle="-", color=COLORS["ink"], lw=0.7))
ax.set_xlim(10, 75); ax.set_ylim(20.2, 28.2)
ax.set_xlabel("Tank temperature (°C)")
ax.set_ylabel("Tank pressure (bar abs)")
ax.legend(loc="lower right", fontsize=8, frameon=True, framealpha=1, edgecolor="white")
fig.savefig(VOL / "figures/out/fig_v2_09_1_meop.png", dpi=200, bbox_inches="tight")
print("wrote fig_v2_09_1_meop.png")
