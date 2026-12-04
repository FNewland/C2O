#!/usr/bin/env python3
"""Figure 12.1: post-mission lifetime against circular altitude (CIRA-72 mean and solar minimum),
with the five- and 25-year lines and the EOSAT-1 points. Data: analysis/ch12_debris.json (D1, D2)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
for _p in list(Path(__file__).resolve().parents[4].glob("design/docs/assets/fonts/Montserrat-*.ttf")) + list(Path.home().glob(".fonts/Montserrat-*.ttf")):
    font_manager.fontManager.addfont(str(_p))

V = Path(__file__).resolve().parents[2]
d = json.loads((V / "analysis" / "ch12_debris.json").read_text())
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
c = d["D2"]; d1 = d["D1"]
fig, ax = plt.subplots(figsize=(6.0, 3.8))
ax.semilogy(c["alt_km"], c["mean_yr"], color="#1f4e79", lw=1.8, label="Mean solar activity (CIRA-72)")
ax.semilogy(c["alt_km"], c["solmin_yr"], color="#c55a11", lw=1.8, label="Solar minimum (0.35 × CIRA-72)")
for y, lab in ((5, "5-year rule (ISED D10; FCC)"), (25, "25-year guideline (IADC)")):
    ax.axhline(y, color="0.45", lw=0.9, ls="--")
    ax.text(352, y * 1.12, lab, color="0.3", fontsize=8)
ax.plot([513], [d1["natural_mean_yr"]], "o", color="#1f4e79")
ax.plot([513], [d1["natural_solmin_yr"]], "o", color="#c55a11")
ax.annotate(f"EOSAT-1 natural decay\n{d1['natural_mean_yr']:.2f} / {d1['natural_solmin_yr']:.2f} yr",
            xy=(513, d1["natural_solmin_yr"]), xytext=(545, 1.2), fontsize=8,
            arrowprops=dict(arrowstyle="-", color="0.4", lw=0.7))
ax.set_xlabel("Circular altitude (km), B = 77.9 kg/m²")
ax.set_ylabel("Lifetime to 120 km (years)")
ax.set_xlim(350, 700); ax.set_ylim(0.2, 300)
ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.93), fontsize=8)
fig.tight_layout()
out = V / "figures" / "out" / "fig_L1_12_1_lifetime.png"
fig.savefig(out, dpi=200)
print(out)
