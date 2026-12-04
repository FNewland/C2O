#!/usr/bin/env python3
"""Figure 14.1: EOSAT-1 altitude against time from the 505.8 km mean geodetic altitude,
B = 77.9 kg/m^2, NRLMSIS 2.1 global mean, sustained F10.7 70/140/200 and the SWPC forecast
(Cycle 24 analogue after 2030-12). Data: analysis/ch14_lifetime.out.json."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL.parents[1] / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as P
import matplotlib.pyplot as plt

o = json.loads((VOL / "analysis" / "ch14_lifetime.out.json").read_text())
h = o["histories_h505p8_B77p9"]
P.apply_style()
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for key, lab, c, ls in (("F200", "F10.7 = 200 sustained", P.COLORS["accent_2"], "-"),
                        ("F140", "F10.7 = 140 sustained", P.COLORS["accent"], "-"),
                        ("F70", "F10.7 = 70 sustained", P.COLORS["accent_3"], "-"),
                        ("pred", "SWPC forecast + Cycle 24 analogue", P.COLORS["ink"], "--"),
                        ("pred_weak26", "SWPC forecast, then F10.7 = 70", P.COLORS["grey"], ":")):
    t, a = zip(*h[key])
    ax.plot(t, a, color=c, ls=ls, label=lab)
ax.axvline(5, color=P.COLORS["grey_light"], lw=1)
ax.text(5.2, 300, "5 years", fontsize=8, color=P.COLORS["grey"])
ax.axvline(25, color=P.COLORS["grey_light"], lw=1)
ax.text(25.2, 300, "25 years", fontsize=8, color=P.COLORS["grey"])
ax.set_xlim(0, 30); ax.set_ylim(100, 520)
ax.set_xlabel("Years from 20 August 2026")
ax.set_ylabel("Mean altitude (km)")
ax.legend(fontsize=8, loc="lower right")
print(P.save(fig, "fig_d3_14_1_decay", VOL / "figures" / "out", strict=False))
