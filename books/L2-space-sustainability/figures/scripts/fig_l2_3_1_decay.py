#!/usr/bin/env python3
"""Figure 3.1 -- altitude against time for natural decay from 513 km and for the 513 x 390 km
disposal orbit (perigee and apogee), at mean solar activity and at solar minimum (CIRA-72 x1 and
x0.35, B = 77.9 kg/m2). Data: analysis/ch03_lifetime.py (ch03_series.out.json)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l2_fig_early_common as c  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

c.apply_style()
C = c.COLORS
s = json.loads((c.ANALYSIS / "ch03_series.out.json").read_text())
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.1), sharey=True)
for ax, case, title in ((a1, "natural", "Natural decay from 513 km"),
                        (a2, "disposal", "Disposal orbit 513 x 390 km")):
    for act, col, ls in (("mean", C["accent"], "-"), ("solmin", C["accent_2"], "-")):
        d = s[f"{case}_{act}"]
        lab = "mean activity" if act == "mean" else "solar minimum (x0.35)"
        if case == "natural":
            ax.plot(d["t_yr"], d["hp_km"], color=col, lw=1.4, label=f"{lab}: {d['t_yr'][-1]:.2f} yr")
        else:
            ax.plot(d["t_yr"], d["ha_km"], color=col, lw=1.2, ls="--")
            ax.plot(d["t_yr"], d["hp_km"], color=col, lw=1.4, label=f"{lab}: {d['t_yr'][-1]:.2f} yr")
    ax.axvline(5.0, color=C["grey"], lw=0.8, ls=":")
    ax.text(5.1, 470, "5 yr", fontsize=7, color=C["grey"])
    ax.set_xlabel("Years after end of mission")
    ax.set_title(title, fontsize=8.5, loc="left")
    ax.legend(fontsize=7, loc="lower left")
a2.text(0.3, 500, "apogee (dashed)", fontsize=6.8, color=C["grey"])
a2.text(0.3, 370, "perigee (solid)", fontsize=6.8, color=C["grey"])
a1.set_ylabel("Altitude (km)")
a1.set_ylim(100, 540)
a1.set_xlim(0, 15)
a2.set_xlim(0, 6)
fig.tight_layout(w_pad=1.5)
c.save(fig, "fig_l2_3_1_decay")
