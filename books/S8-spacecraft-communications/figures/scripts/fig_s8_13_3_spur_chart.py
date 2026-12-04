#!/usr/bin/env python3
"""Figure 13.3 - EOSAT-1 emitters, their products and the victim bands (spur chart)."""
import json
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent
OUT = HERE.parent/"out"; OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False, "figure.facecolor": "white"})
f_s, f_u, f_clk = 2200.0, 437.5, 80.0
fig, ax = plt.subplots(figsize=(7.0, 3.4))
# victim bands (screen windows +/-15 MHz) and preselector
for fc, lab in ((2025.0, "S-band TC RX"), (1575.42, "GPS L1"), (1227.60, "GPS L2")):
    ax.axvspan(fc-15, fc+15, color="#fdf0e6", zorder=0)
    ax.text(fc, 3.55, lab, ha="center", fontsize=7.5, color="#c55a11")
ax.axvspan(2025, 2110, ymin=0, ymax=0.06, color="#c55a11", alpha=0.4)
ax.text(2067, 0.05, "RX preselector", ha="center", fontsize=6.5)
# rows: 1 two-transmitter products to 7th order, 2 OBC clock harmonics, 3 clock x carrier
prods = set()
for m in range(-7, 8):
    for n in range(-7, 8):
        o = abs(m)+abs(n)
        if 0 < o <= 7:
            f = m*f_s+n*f_u
            if 900 < f < 2400: prods.add((round(f, 2), o))
for f, o in prods:
    ax.plot([f, f], [2.6, 2.6+0.12*(8-o)], color="#1f4e79", lw=1)
for k in range(12, 30):
    ax.plot([k*f_clk]*2, [1.6, 2.2], color="#2e7d32", lw=1)
for k in (-5, -4, -3, -2, -1, 1, 2):
    f = f_s + k*f_clk
    if f < 2400: ax.plot([f]*2, [0.6, 1.2], color="#6a1b9a", lw=1)
ax.plot([f_s]*2, [0.3, 3.4], color="black", lw=1.2, ls="--"); ax.text(f_s+5, 3.2, "S-band TX 2200", fontsize=7)
ax.set_yticks([0.9, 1.9, 2.9]); ax.set_yticklabels(["2200 MHz +/- k x 80 MHz", "80 MHz clock harmonics", "m x 2200 + n x 437.5\n(order <= 7)"])
ax.tick_params(axis="y", length=0)
ax.set_xlim(900, 2400); ax.set_ylim(0, 3.8); ax.set_xlabel("Frequency (MHz)")
fig.tight_layout(); fig.savefig(OUT/"fig_s8_13_3_spur_chart.png", dpi=200)
