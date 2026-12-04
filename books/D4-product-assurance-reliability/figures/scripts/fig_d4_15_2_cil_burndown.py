#!/usr/bin/env python3
"""Figure 15.2: EOSAT-1 critical-item list burn-down to the acceptance review, by close-out
route (values from analysis/ch15_ncr_cil.py, which imports the Chapter 5 FMECA)."""
from _d4style import plt, COLORS, save
import ch15_ncr_cil as c

revs = c.REVIEWS
routes = {"design change": lambda x: x["route"].startswith("design change"),
          "verification test": lambda x: ("test" in x["route"]) and not x["route"].startswith("design change"),
          "retention rationale / analysis": lambda x: not x["route"].startswith("design change") and "test" not in x["route"]}
cols = [COLORS["accent_2"], COLORS["accent"], COLORS["grey"]]
fig, ax = plt.subplots(figsize=(7.0, 3.9))
bottom = [0] * len(revs)
for (name, f), col in zip(routes.items(), cols):
    vals = []
    for k, rv in enumerate(revs):
        closed_by = set(revs[1:k + 1])
        vals.append(sum(1 for x in c.cil if f(x) and x["closes"] not in closed_by))
    ax.bar(range(len(revs)), vals, bottom=bottom, color=col, width=0.55, label=name)
    bottom = [b + v for b, v in zip(bottom, vals)]
for k, rv in enumerate(revs):
    ax.text(k, c.open_at[rv] + 0.4, str(c.open_at[rv]), ha="center", fontsize=9)
ax.set_xticks(range(len(revs))); ax.set_xticklabels(revs)
ax.set_ylabel("Open critical items"); ax.set_ylim(0, 23)
ax.legend(frameon=False, fontsize=8)
ax.grid(axis="x", visible=False)
save(fig, "fig_d4_15_2_cil_burndown")
