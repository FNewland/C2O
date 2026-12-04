#!/usr/bin/env python3
"""Figure 15.3: battery temperature after its 8 W heater sticks ON, nominal (cooler off) and hot cases,
network model. Data: analysis/ch15_stuck_heater.json. CC BY 4.0.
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
d = json.loads((A / "ch15_stuck_heater.json").read_text())
fig, ax = plt.subplots(figsize=(7.5, 4))
for key, col, lab in (("battery_hot", COLORS["accent_2"], "hot case"),
                      ("battery_nominal", COLORS["accent"], "nominal case (cooler off)")):
    ax.plot(np.array(d[key]["trace_t_min"]) / 60, d[key]["trace_C"], color=col, lw=1.4, label=lab)
for y, lab in ((40, "yellow +40"), (45, "red +45"), (50, "EMG-006 hazard +50")):
    ax.axhline(y, color=COLORS["grey"], lw=0.8, ls="--")
    ax.text(0.1, y + 0.6, lab, fontsize=8)
ax.set_xlabel("Time since the heater stuck ON (h)")
ax.set_ylabel("Battery temperature (°C)")
ax.set_title("Stuck-on battery heater, EOSAT-1 network")
ax.legend(loc="lower right")
fig.tight_layout()
fig.savefig(OUT / "fig_S2_15_3_stuck_heater.png", dpi=200)
print(OUT / "fig_S2_15_3_stuck_heater.png")
