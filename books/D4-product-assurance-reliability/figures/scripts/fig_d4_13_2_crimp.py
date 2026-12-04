#!/usr/bin/env python3
"""Figure 13.2: minimum crimp tensile strength against wire size (typical values for ESCC wires,
ECSS-Q-ST-70-26C Rev.1 Table B-1, redrawn as a plot) and the implied intrinsic wire strength
(minimum / 0.75, clause 5.4.3.2). Values are imported from analysis/ch13_harness.py."""
from _d4style import plt, COLORS, save
import ch13_harness as h

awg = sorted(h.CRIMP_MIN_N, reverse=True)
fmin = [h.CRIMP_MIN_N[a] for a in awg]
fint = [f / 0.75 for f in fmin]
fig, ax = plt.subplots(figsize=(7.0, 4.0))
x = range(len(awg))
ax.bar([i - 0.2 for i in x], fmin, width=0.4, color=COLORS["accent"], label="minimum crimp strength (75 %)")
ax.bar([i + 0.2 for i in x], fint, width=0.4, color=COLORS["grey_light"], label="implied intrinsic wire strength")
for i, a in enumerate(awg):
    ax.text(i - 0.2, fmin[i] * 1.12, f"{fmin[i]}", ha="center", fontsize=8)
ax.set_yscale("log"); ax.set_ylim(20, 600)
ax.set_xticks(list(x)); ax.set_xticklabels([f"{a} AWG" for a in awg])
ax.set_ylabel("Axial pull force, N")
ax.axvspan(-0.5, 2.5, color=COLORS["band"], zorder=0)
ax.text(1.0, 450, "silver-plated copper alloy\n(28-24 AWG)", ha="center", fontsize=8)
ax.text(4.5, 450, "silver-plated pure copper", ha="center", fontsize=8)
ax.legend(loc="lower right", frameon=False, fontsize=8)
ax.grid(axis="x", visible=False)
save(fig, "fig_d4_13_2_crimp")
