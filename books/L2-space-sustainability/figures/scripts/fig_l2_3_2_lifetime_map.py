#!/usr/bin/env python3
"""Figure 3.2 -- circular-orbit lifetime against initial altitude for B = 25.5, 77.9 and
150 kg/m2 at mean solar activity (solid) and solar minimum (dashed), CIRA-72 exponential
table; 5- and 25-year lines. Data: analysis/ch03_lifetime.py (lifetime_map)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l2_fig_early_common as c  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

c.apply_style()
C = c.COLORS
m = json.loads((c.ANALYSIS / "ch03_series.out.json").read_text())["lifetime_map"]
h = m["h_km"]
fig, ax = plt.subplots(figsize=(6.6, 3.6))
for Bv, col in (("25.5", C["accent_3"]), ("77.9", C["accent"]), ("150", C["accent_2"])):
    ax.plot(h, m[f"B{Bv}_mean"], color=col, lw=1.4, label=f"B = {Bv} kg/m$^2$, mean")
    ax.plot(h, m[f"B{Bv}_solmin"], color=col, lw=1.1, ls="--", label=f"B = {Bv} kg/m$^2$, solar min.")
ax.set_yscale("log")
ax.set_ylim(0.05, 300)
ax.set_xlim(300, 800)
for y, t in ((5, "5 yr (FCC, ISED, ESA)"), (25, "25 yr (IADC, ISO 24113)")):
    ax.axhline(y, color=C["grey"], lw=0.8, ls=":")
    ax.text(305, y * 1.12, t, fontsize=7, color=C["grey"])
ax.axvline(513, color=C["ink"], lw=0.7)
ax.text(517, 0.065, "EOSAT-1, 513 km", fontsize=7)
ax.set_xlabel("Initial circular altitude (km)")
ax.set_ylabel("Orbital lifetime (years)")
ax.legend(fontsize=6.5, loc="upper center", ncol=3, bbox_to_anchor=(0.5, -0.17))
c.save(fig, "fig_l2_3_2_lifetime_map")
