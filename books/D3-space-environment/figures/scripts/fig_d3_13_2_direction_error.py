#!/usr/bin/env python3
"""Figure 13.2: direction error of the simulator dipole (after reversing its sign) and of the
IGRF-14 centred dipole against full IGRF-14, first orbit. Data: ch13_igrf_vs_dipole.out.json."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL.parents[1] / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as P
import matplotlib.pyplot as plt

d = json.loads((VOL / "analysis" / "ch13_igrf_vs_dipole.out.json").read_text())["series_first_orbit"]
P.apply_style()
fig, (ax, ax2) = plt.subplots(2, 1, figsize=(6.4, 4.4), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
ax.plot(d["t_min"], d["dir_err_deg"], color=P.COLORS["accent_2"], label="Simulator dipole, sign reversed")
ax.plot(d["t_min"], d["dir_err_deg1_deg"], color=P.COLORS["accent_3"], lw=1.2, ls=":", label="IGRF-14 degree 1")
ax.set_ylabel("Direction error (deg)")
ax.legend(fontsize=8, loc="upper right")
ax2.plot(d["t_min"], d["lat"], color=P.COLORS["grey"], lw=1.2)
ax2.set_ylabel("Latitude (deg)")
ax2.set_xlabel("Time from TLE epoch (min)")
ax2.set_xlim(0, max(d["t_min"]))
out = P.save(fig, "fig_d3_13_2_direction_error", VOL / "figures" / "out", strict=False)
print(out)
