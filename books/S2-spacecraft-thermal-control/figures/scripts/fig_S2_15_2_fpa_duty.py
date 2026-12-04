#!/usr/bin/env python3
"""Figure 15.2: highest FPA cooler floor reached during the imaging block against imaging duty, hot and
nominal environments; setpoint and readiness lines. Data: analysis/ch15_fpa_duty.json. CC BY 4.0.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

apply_style()
A = VOL / "analysis"
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
d = json.loads((A / "ch15_fpa_duty.json").read_text())
fig, ax = plt.subplots(figsize=(7.5, 4.2))
for env, col in (("hot", COLORS["accent_2"]), ("tm90_hot", COLORS["accent_5"]), ("nominal", COLORS["accent"])):
    rows = d["sweep"][env]
    ax.plot([100 * r["d"] for r in rows], [r["floor_max_C"] for r in rows], "o-", color=col, ms=4,
            label={"hot": "simulator hot set", "tm90_hot": "Chapter 2 TM 90-min hot set",
                   "nominal": "nominal environment"}[env])
ax.axhline(-15, color=COLORS["ink"], lw=0.9)
ax.text(99, -14.4, "setpoint -15 °C", ha="right", fontsize=8)
ax.axhline(-10, color=COLORS["grey"], lw=0.9, ls="--")
ax.text(99, -9.4, "readiness limit (setpoint + 5 K)", ha="right", fontsize=8)
ax.axvspan(77.9, 83.7, color=COLORS["band"], lw=0)
ax.text(80.8, 4, "power-sustainable\nduty (O1)", ha="center", fontsize=8)
ax.set_xlabel("Imaging duty (% of orbit, one block centred on orbit noon)")
ax.set_ylabel("Highest cooler floor during imaging (°C)")
ax.set_title("FPA cooler authority against imaging duty, beta -31.2°")
ax.legend(loc="lower right")
fig.tight_layout()
fig.savefig(OUT / "fig_S2_15_2_fpa_duty.png", dpi=200)
print(OUT / "fig_S2_15_2_fpa_duty.png")
