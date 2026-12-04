#!/usr/bin/env python3
"""Figure 13.3: EOSAT-1 PDM line currents at the worst bus voltage, configured overcurrent trip
levels (simulation.yaml) and the derated current of a 24 AWG conductor in the 18-wire bundle
(MSFC-STD-3012A, 200 C and 150 C wire). Values from analysis/ch13_harness.py."""
from _d4style import plt, COLORS, save
import ch13_harness as h

rows = h.rows
names = [r["line"] for r in rows]
x = range(len(rows))
fig, ax = plt.subplots(figsize=(7.6, 4.2))
ax.bar(x, [r["i_worst"] for r in rows], width=0.55, color=COLORS["accent"], label="worst-case line current")
ax.scatter(x, [r["trip_a"] for r in rows], marker="v", s=55, color=COLORS["accent_2"], zorder=3,
           label="configured overcurrent trip")
ax.axhline(h.I_der["200C"], color=COLORS["ink"], lw=1.0, ls="--")
ax.axhline(h.I_der["150C"], color=COLORS["grey"], lw=1.0, ls=":")
ax.text(8.45, h.I_der["200C"] + 0.05, "24 AWG in bundle, 200 °C wire", ha="right", fontsize=8)
ax.text(8.45, h.I_der["150C"] + 0.05, "24 AWG in bundle, 150 °C wire", ha="right", fontsize=8, color=COLORS["grey"])
ax.set_xticks(list(x)); ax.set_xticklabels(names, rotation=30, ha="right")
ax.set_ylabel("Current, A"); ax.set_ylim(0, 2.8)
ax.legend(loc="center left", bbox_to_anchor=(0.0, 0.72), frameon=False, fontsize=8)
ax.grid(axis="x", visible=False)
save(fig, "fig_d4_13_3_trip_coordination")
