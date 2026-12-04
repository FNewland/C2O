#!/usr/bin/env python3
"""Figure 15.3: probability of no perforation of the EOSAT-1 body wall over two years against
Al wall thickness (all six faces). Data: analysis/ch15_mmod.out.json."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL.parents[1] / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as P
import matplotlib.pyplot as plt

o = json.loads((VOL / "analysis" / "ch15_mmod.out.json").read_text())
bt = o["by_thickness"]
t = [float(k) for k in bt]; p = [bt[k]["PNP"] for k in bt]
P.apply_style()
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.plot(t, p, marker="o", color=P.COLORS["accent"])
ax.axhline(0.99, color=P.COLORS["grey"], ls="--", lw=1)
ax.text(0.55, 0.993, "PNP = 0.99", fontsize=8, color=P.COLORS["grey"])
ax.axvline(o["t_for_PNP_0p99_mm"], color=P.COLORS["grey_light"], lw=1)
ax.set_xlabel("Aluminium wall thickness (mm)")
ax.set_ylabel("Probability of no perforation")
ax.set_ylim(0.3, 1.0)
print(P.save(fig, "fig_d3_15_3_png", VOL / "figures" / "out", strict=False))
