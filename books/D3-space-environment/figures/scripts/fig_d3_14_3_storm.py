#!/usr/bin/env python3
"""Figure 14.3: orbit-averaged NRLMSIS 2.1 density on EOSAT-1's orbit geometry through the
May 2024 storm, with the observed 3-hour Kp (GFZ). Data: analysis/ch14_storm_drag.out.json."""
import json, sys
from datetime import datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL.parents[1] / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as P
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

o = json.loads((VOL / "analysis" / "ch14_storm_drag.out.json").read_text())
s = o["series"]
t = [datetime.fromisoformat(x) for x in s["t"]]
P.apply_style()
fig, (ax, ax2) = plt.subplots(2, 1, figsize=(6.4, 4.4), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
ax.plot(t, [r * 1e12 for r in s["rho"]], color=P.COLORS["accent"])
ax.axhline(o["quiet_rho_6_7May"] * 1e12, color=P.COLORS["grey"], ls="--", lw=1)
ax.text(t[1], o["quiet_rho_6_7May"] * 1e12 * 1.08, "6-7 May mean", fontsize=8, color=P.COLORS["grey"])
ax.set_ylabel(r"Density ($10^{-12}$ kg/m$^3$)")
ax2.bar(t, s["kp"], width=0.11, color=P.COLORS["accent_2"])
ax2.set_ylabel("Kp"); ax2.set_ylim(0, 9.5)
ax2.xaxis.set_major_formatter(mdates.DateFormatter("%d May"))
ax2.set_xlabel("2024 (UTC)")
print(P.save(fig, "fig_d3_14_3_storm", VOL / "figures" / "out", strict=False))
