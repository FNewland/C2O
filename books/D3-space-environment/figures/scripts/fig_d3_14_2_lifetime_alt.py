#!/usr/bin/env python3
"""Figure 14.2: natural lifetime against initial (mean geodetic) altitude for B = 77.9 kg/m^2,
sustained F10.7 70/140/200 and the forecast from August 2026, with the 5- and 25-year limits.
Data: analysis/ch14_lifetime.out.json."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL.parents[1] / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as P
import matplotlib.pyplot as plt

o = json.loads((VOL / "analysis" / "ch14_lifetime.out.json").read_text())["life_vs_alt"]
P.apply_style()
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for key, lab, c, ls in (("F70", "F10.7 = 70", P.COLORS["accent_3"], "-"),
                        ("F140", "F10.7 = 140", P.COLORS["accent"], "-"),
                        ("F200", "F10.7 = 200", P.COLORS["accent_2"], "-"),
                        ("forecast", "forecast from Aug 2026", P.COLORS["ink"], "--")):
    pts = [(h, y) for h, y in zip(o["h_km"], o[key]) if y < 399]
    ax.semilogy([p[0] for p in pts], [p[1] for p in pts], color=c, ls=ls, label=lab)
for y, t in ((5, "5-year rule"), (25, "25-year guideline")):
    ax.axhline(y, color=P.COLORS["grey"], lw=1, ls="--")
    ax.text(302, y * 1.12, t, fontsize=8, color=P.COLORS["grey"])
ax.axvline(505.8, color=P.COLORS["grey_light"], lw=1)
ax.text(508, 0.12, "EOSAT-1", fontsize=8, color=P.COLORS["grey"])
ax.set_xlabel("Initial mean altitude (km)")
ax.set_ylabel("Lifetime (years)")
ax.set_xlim(300, 700); ax.set_ylim(0.05, 400)
ax.legend(fontsize=8, loc="lower right")
print(P.save(fig, "fig_d3_14_2_lifetime_alt", VOL / "figures" / "out", strict=False))
