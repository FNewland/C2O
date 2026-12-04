#!/usr/bin/env python3
"""Fig 12.2 -- predicted SoC at separation against days since final charge (X5 drain and x2, x3),
with the separation-SoC floor from ch13 and the X5 60-day storage limit."""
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

import numpy as np
R = json.loads((AN / "ch12_results.json").read_text())
r = R["B.drain_rate"]["value"]
floor = R["C.SoC_floor_rule"]["value"]
d = np.linspace(0, 200, 401)
fig, ax = plt.subplots(figsize=(7.0, 3.6))
for s0, col in ((R["B.SoC_final[DR09]"]["value"], C["accent"]), (R["B.SoC_final[X5]"]["value"], C["accent_2"])):
    for m, ls in ((1, "-"), (2, "--"), (3, ":")):
        ax.plot(d, s0 - m * r * d, color=col, ls=ls, lw=1.6,
                label=f"final charge {s0:.0f} %, drain x{m}")
ax.axhline(floor, color=C["ink"], lw=1.0)
ax.text(140, floor + 0.3, f"separation-SoC floor {floor} %", fontsize=8)
ax.axvline(60, color=C["grey"], lw=0.9, ls="--")
ax.text(61, 93.3, "X5 storage limit 60 d", fontsize=8, color=C["grey"])
ax.axvline(30, color=C["grey_light"], lw=0.9)
ax.text(31, 93.3, "close-out L-30", fontsize=8, color=C["grey"])
ax.set_xlim(0, 200); ax.set_ylim(76, 94)
ax.set_xlabel("Days from final charge to separation"); ax.set_ylabel("Predicted SoC at separation (%)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), fontsize=7.5, ncol=3)
save(fig, "fig_v2_12_2_soc_storage")
