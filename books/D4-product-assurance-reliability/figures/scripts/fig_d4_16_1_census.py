#!/usr/bin/env python3
"""Figure 16.1: what the open census and survival studies report, each with its own definition,
and 95 % Wilson intervals where the counts are published (analysis/ch16_redundancy_vs_test.py)."""
from _d4style import plt, COLORS, save
import ch16_redundancy_vs_test as a

rows = [  # label, value, interval or None, colour
    ("Swartwout 2013: first 13 CubeSats\nthat failed their mission", a.census["Swartwout 2013, first 13 CubeSats: failed"], COLORS["accent"]),
    ("Kaminskiy 2015: launch failure\n(34 of 96)", tuple(1 - x for x in a.census["Kaminskiy 2015, launch success"]), COLORS["accent_2"]),
    ("Jacklin 2019: small satellites 2000-2008\nfailed or partly failed (40 of 139)", a.census["Jacklin 2019, 2000-2008 failed or partly failed"], COLORS["accent"]),
    ("Jacklin 2019: small satellites 2009-2016\nfailed or partly failed (163 of 383)", a.census["Jacklin 2019, 2009-2016 failed or partly failed"], COLORS["accent"]),
    ("Kaminskiy 2015 Weibull: launched CubeSats\nnot surviving one year", (1 - a.R1y0, None, None), COLORS["grey"]),
    ("Villela 2019: about 75 % success\nexcluding launch failures (about 25 % not)", (0.25, None, None), COLORS["grey"]),
]
fig, ax = plt.subplots(figsize=(7.6, 4.4))
for i, (lab, v, col) in enumerate(rows):
    y = len(rows) - 1 - i
    p, lo, hi = v
    if lo is not None:
        lo2, hi2 = (min(lo, hi), max(lo, hi))
        ax.plot([lo2, hi2], [y, y], color=col, lw=2.2)
    ax.plot(p, y, "o", color=col, ms=7)
    ax.text(p, y + 0.22, f"{p:.2f}", ha="center", fontsize=8)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=8)
ax.set_xlim(0, 1); ax.set_xlabel("Fraction (definition as labelled); bars are 95 % Wilson intervals")
ax.grid(axis="y", visible=False)
save(fig, "fig_d4_16_1_census")
