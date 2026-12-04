#!/usr/bin/env python3
"""Figure 15.1: cumulative flux against particle diameter at EOSAT-1's orbit (2027): NASA-90
debris (cross-sectional) and Grun meteoroids (one-sided plate, Earth focusing and shielding),
with the perforation diameters of 1.5 mm and 2.5 mm Al walls at normal impact.
Data: analysis/ch15_mmod.out.json."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL.parents[1] / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as P
import matplotlib.pyplot as plt

o = json.loads((VOL / "analysis" / "ch15_mmod.out.json").read_text())
c = o["curve"]
P.apply_style()
fig, ax = plt.subplots(figsize=(6.4, 3.8))
d_mm = [x * 10 for x in c["d_cm"]]
ax.loglog(d_mm, c["debris_cross"], color=P.COLORS["accent"], label="Debris, NASA-90 (per m$^2$ cross-section)")
ax.loglog(d_mm, c["met_plate"], color=P.COLORS["accent_2"], ls="--", label="Meteoroids, Grün (per m$^2$ plate)")
for t, ls in (("1.5", ":"), ("2.5", "-.")):
    dc = o["by_thickness"][t]["dcrit_debris_normal_mm"]
    ax.axvline(dc, color=P.COLORS["grey"], ls=ls, lw=1)
    ax.text(dc * 1.05, 2e2, f"{t} mm wall", rotation=90, fontsize=8, color=P.COLORS["grey"], va="top")
ax.set_xlabel("Particle diameter (mm)")
ax.set_ylabel("Flux of larger particles (m$^{-2}$ yr$^{-1}$)")
ax.set_xlim(0.01, 100); ax.set_ylim(1e-9, 1e3)
ax.legend(fontsize=8, loc="lower left")
print(P.save(fig, "fig_d3_15_1_flux", VOL / "figures" / "out", strict=False))
