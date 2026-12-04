#!/usr/bin/env python3
"""Figure 2.1: solar flux over a year at 1 AU-scaled distance (S0 = 1361 W/m2).

Data: analysis/ch02_solar_spectrum.json (c2o_core Sun distance, calendar 2027).
Output: figures/out/fig_S2_02_1_solar_year.png (200 dpi). CC BY 4.0.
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


d = json.loads((AN / "ch02_solar_spectrum.json").read_text())
se, sc = d["solar_ephemeris_2027"], d["solar_conic"]
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.plot(se["days"], se["S"], color=COLORS["accent"], label="S = 1361 (1 AU / r)², Sun ephemeris 2027")
ax.axhline(1361, color=COLORS["grey"], lw=1, ls=":", label="1361 W/m² (1 AU)")
for v, lab in ((1414, "configured hot set 1414"), (1322, "configured cold set 1322")):
    ax.axhline(v, color=COLORS["accent_2"], lw=1, ls="--")
    ax.text(362, v + 2, lab, ha="right", fontsize=7.5, color=COLORS["accent_2"])
ax.annotate(f"perihelion {se['max_W_m2']:.1f} W/m²\n{se['max_date']}", (3, se["max_W_m2"]), (40, 1395), fontsize=8,
            arrowprops=dict(arrowstyle="->", color=COLORS["ink"], lw=0.7))
ax.annotate(f"aphelion {se['min_W_m2']:.1f} W/m²\n{se['min_date']}", (186, se["min_W_m2"]), (210, 1330), fontsize=8,
            arrowprops=dict(arrowstyle="->", color=COLORS["ink"], lw=0.7))
ax.set_xlabel("Day of year 2027")
ax.set_ylabel("Solar flux (W/m²)")
ax.set_xlim(0, 364)
ax.set_ylim(1305, 1425)
ax.legend(loc="lower left")
save(fig, "fig_S2_02_1_solar_year")
