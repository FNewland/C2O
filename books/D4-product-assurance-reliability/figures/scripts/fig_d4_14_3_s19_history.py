#!/usr/bin/env python3
"""Figure 14.3: correction history of EOSAT-1's S19 event-action table as recorded in
monitoring/s19_rules.yaml and the content test, read as a software nonconformance record."""
from _d4style import plt, COLORS, save
import ch14_sw_audit as a

dates = list(a.corrected.keys())
counts = [len(a.corrected[d]) for d in dates]
fig, ax = plt.subplots(figsize=(7.0, 3.6))
ax.bar(range(len(dates)), counts, color=COLORS["accent"], width=0.55, label="actions corrected (rule kept)")
ax.bar([1], [len(a.deleted)], bottom=[counts[1]], color=COLORS["grey_light"], width=0.55, label="corrected, then deleted (1004, 1005)")
for i, d in enumerate(dates):
    ax.text(i, counts[i] + (len(a.deleted) if i == 1 else 0) + 0.2, ", ".join(str(x) for x in a.corrected[d]), ha="center", fontsize=7)
ax.bar([3], [len(a.trigger_drift_open)], color=COLORS["accent_2"], width=0.55, label="trigger drift still open (1001, 2004)")
ax.set_xticks(range(4)); ax.set_xticklabels(dates + ["open at\nbaseline freeze"])
ax.set_ylabel("Number of rules"); ax.set_ylim(0, 10)
ax.legend(frameon=False, fontsize=8, loc="upper right")
ax.grid(axis="x", visible=False)
save(fig, "fig_d4_14_3_s19_history")
