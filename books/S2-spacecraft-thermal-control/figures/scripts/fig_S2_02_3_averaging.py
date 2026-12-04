#!/usr/bin/env python3
"""Figure 2.3: engineering extreme albedo and OLR against averaging time, high-inclination orbits.

Data: NASA/TM-2001-211221 Table 4.2.3-3, as transcribed in analysis/ch02_environment_cases.json
(albedo at solar zenith angle 0, before the orbit-average correction). Replotted, not copied.
Output: figures/out/fig_S2_02_3_averaging.png (200 dpi). CC BY 4.0.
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


d = json.loads((AN / "ch02_environment_cases.json").read_text())
tm = d["tm_table_high_inclination"]
t = np.array([16, 128, 896, 1800, 5400, 21600, 86400]) / 60.0
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.8))
a1.semilogx(t, [x[0] for x in tm["hot"]["max_albedo"]], "o-", color=COLORS["accent_2"], label="maximum albedo case")
a1.semilogx(t, [x[0] for x in tm["cold"]["min_albedo"]], "o-", color=COLORS["accent"], label="minimum albedo case")
a1.semilogx(t, [x[0] for x in tm["hot"]["combined"]], "s--", color=COLORS["accent_2"], ms=4, lw=1, label="combined hot")
a1.semilogx(t, [x[0] for x in tm["cold"]["combined"]], "s--", color=COLORS["accent"], ms=4, lw=1, label="combined cold")
a1.axhline(tm["mean"][0], color=COLORS["grey"], ls=":", lw=1, label="mean 0.23")
a1.set_ylabel("Albedo (SZA = 0 reference)")
a2.semilogx(t, [x[1] for x in tm["hot"]["max_olr"]], "o-", color=COLORS["accent_2"], label="maximum OLR case")
a2.semilogx(t, [x[1] for x in tm["cold"]["min_olr"]], "o-", color=COLORS["accent"], label="minimum OLR case")
a2.semilogx(t, [x[1] for x in tm["hot"]["combined"]], "s--", color=COLORS["accent_2"], ms=4, lw=1, label="combined hot")
a2.semilogx(t, [x[1] for x in tm["cold"]["combined"]], "s--", color=COLORS["accent"], ms=4, lw=1, label="combined cold")
a2.axhline(tm["mean"][1], color=COLORS["grey"], ls=":", lw=1, label="mean 211 W/m²")
a2.set_ylabel("OLR (W/m²)")
for ax in (a1, a2):
    ax.set_xlabel("Averaging time (min)")
    for tt, lab in ((2.2, "panels"), (12, "wings, units"), (118, "body")):
        ax.axvline(tt, color=COLORS["accent_3"], lw=0.8, alpha=0.7)
        ax.text(tt * 1.08, ax.get_ylim()[0] if False else (0.52 if ax is a1 else 335), lab, fontsize=7, color=COLORS["accent_3"], va="top")
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=3)
a1.set_ylim(0, 0.55)
a2.set_ylim(90, 345)
fig.suptitle("NASA/TM-2001-211221, high-inclination orbits; green lines: EOSAT-1 node time constants", fontsize=9)
fig.tight_layout()
save(fig, "fig_S2_02_3_averaging")
