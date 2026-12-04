#!/usr/bin/env python3
"""Figure 14.3: where each case study's fault entered the life cycle, which check could have
caught it, and where it caused the failure. Qualitative; from ARIANE501, PATHFINDER, MCO and
SCHIAPARELLI as summarised in Ch. 14 section 14.6."""
from _s7fig import plt, COLORS, save
phases = ["requirements\n& reuse decision", "design", "code", "integration\n& test", "operation"]
cases = [("Ariane 501 (1996)", 0, 3, 4), ("Mars Pathfinder (1997)", 1, 3, 4),
         ("Mars Climate Orbiter (1999)", 2, 3, 4), ("Schiaparelli (2016)", 1, 3, 4)]
fig, ax = plt.subplots(figsize=(9, 3.8))
for i, (name, fault, check, fail) in enumerate(cases):
    y = len(cases) - 1 - i
    ax.plot([fault, fail], [y, y], color=COLORS["grey_light"], lw=3, zorder=1)
    ax.scatter(fault, y, marker="X", s=110, color=COLORS["accent_2"], zorder=3, label="fault introduced" if i == 0 else None)
    ax.scatter(check, y, marker="o", s=110, facecolors="white", edgecolors=COLORS["accent"], linewidths=1.8, zorder=3, label="check that could have caught it" if i == 0 else None)
    ax.scatter(fail, y, marker="*", s=200, color=COLORS["ink"], zorder=3, label="failure in flight" if i == 0 else None)
ax.set_yticks(range(len(cases))); ax.set_yticklabels([c[0] for c in cases][::-1])
ax.set_xticks(range(len(phases))); ax.set_xticklabels(phases, fontsize=8)
ax.set_xlim(-0.4, 4.4); ax.set_ylim(-0.6, len(cases) - 0.4)
ax.grid(axis="y", visible=False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=3, frameon=False, fontsize=8)
save(fig, "fig_s7_14_3_cases")
