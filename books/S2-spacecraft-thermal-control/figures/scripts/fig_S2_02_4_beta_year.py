#!/usr/bin/env python3
"""Figure 2.4: EOSAT-1 beta angle over a year and eclipse fraction (cylindrical vs SGP4 propagated).

Data: analysis/ch02_eclipse_models.json. Output: figures/out/fig_S2_02_4_beta_year.png. CC BY 4.0.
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


d = json.loads((AN / "ch02_eclipse_models.json").read_text())
days = np.array(d["days"])
fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 5.4), sharex=True)
a1.plot(days, d["beta_deg"], color=COLORS["accent"], label="analytic (Sun ephemeris + SGP4 node rate)")
B = d["propagated"]["rows"]
a1.plot([r["day"] for r in B], [r["beta_deg"] for r in B], color=COLORS["accent_2"], lw=1, ls="--", label="SGP4 propagated orbit")
a1.set_ylabel("β (deg)")
a1.legend(fontsize=8)
a2.plot(days, d["analytic"]["f_cyl_series"], color=COLORS["accent"], label="cylindrical shadow, 513 km")
a2.plot([r["day"] for r in B], [r["f_dark_weighted"] for r in B], color=COLORS["accent_2"], lw=1.2,
        label="SGP4 + conical umbra/penumbra (light-weighted)")
a2.axhspan(0.351, 0.372, color=COLORS["grey_light"], alpha=0.4, label="O1 NUMBER_LOG range 0.351-0.372")
a2.set_ylabel("Eclipse fraction")
a2.set_xlabel("Days from 2026-08-20 (TLE epoch)")
a2.legend(fontsize=8, loc="lower left")
save(fig, "fig_S2_02_4_beta_year")
