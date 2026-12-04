#!/usr/bin/env python3
"""Figure 13.1: |B| along the first EOSAT-1 orbit, IGRF-14 against the simulator dipole.
Data: analysis/ch13_igrf_vs_dipole.out.json (run analysis/ch13_igrf_vs_dipole.py first)."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL.parents[1] / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as P
import matplotlib.pyplot as plt

d = json.loads((VOL / "analysis" / "ch13_igrf_vs_dipole.out.json").read_text())["series_first_orbit"]
P.apply_style()
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.plot(d["t_min"], d["B_igrf_uT"], color=P.COLORS["accent"], label="IGRF-14 (degree 13)")
ax.plot(d["t_min"], d["B_deg1_uT"], color=P.COLORS["accent_3"], lw=1.2, ls=":", label="IGRF-14 degree 1 (centred dipole)")
ax.plot(d["t_min"], d["B_sim_uT"], color=P.COLORS["accent_2"], ls="--", label="Simulator tilted dipole")
ax.set_xlabel("Time from TLE epoch (min)")
ax.set_ylabel(r"$|B|$ ($\mu$T)")
ax.set_xlim(0, max(d["t_min"]))
i = min(range(len(d["B_igrf_uT"])), key=lambda k: d["B_igrf_uT"][k])
ax.annotate("South Atlantic Anomaly", xy=(d["t_min"][i], d["B_igrf_uT"][i]),
            xytext=(d["t_min"][i] + 8, d["B_igrf_uT"][i] - 3), fontsize=8,
            arrowprops=dict(arrowstyle="->", lw=0.8))
ax.set_ylim(15, 60)
ax.legend(loc="upper center", fontsize=8, ncol=2)
out = P.save(fig, "fig_d3_13_1_igrf_vs_dipole", VOL / "figures" / "out", strict=False)
print(out)
