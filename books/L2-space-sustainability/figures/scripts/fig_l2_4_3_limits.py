#!/usr/bin/env python3
"""Figure 4.3 -- post-mission lifetime limits by instrument against EOSAT-1's natural and
disposal lifetimes: CIRA-72 mean and x0.35 cases (H1, H3), the end-of-mission ensemble p50 and
p90 (ch03 L7) and the sustained-F10.7-70 NRLMSIS bound (ch03 L5). Data: ch04_rules_matrix.out.json."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l2_fig_early_common as c  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

c.apply_style()
C = c.COLORS
r = json.loads((c.ANALYSIS / "ch04_rules_matrix.out.json").read_text())["R3"]
labels = ["Natural,\nmean", "Natural,\nsolar min.", "Natural,\nensemble p50", "Disposal,\nmean",
          "Disposal,\nsolar min.", "Disposal,\nensemble p50", "Disposal,\nensemble p90", "Disposal,\nF10.7 = 70 held"]
vals = [r["natural_mean_yr"], r["natural_solmin_yr"], r["ensemble_natural_p50_yr"], r["disposal_mean_yr"],
        r["disposal_solmin_yr"], r["ensemble_disposal_p50_yr"], r["ensemble_disposal_p90_yr"], r["msis_disposal_F70_yr"]]
cols = [C["accent_2"]] * 3 + [C["accent"]] * 5
fig, ax = plt.subplots(figsize=(7.4, 3.4))
b = ax.bar(range(len(vals)), vals, color=cols, width=0.62)
for bb, v in zip(b, vals):
    ax.text(bb.get_x() + bb.get_width() / 2, v * 1.06, f"{v:.2f}", ha="center", fontsize=7)
ax.set_yscale("log")
ax.set_ylim(0.8, 60)
ax.axhline(5, color=C["accent_4"], lw=1.0, ls="--", label="5 yr: FCC 22-74, ISED D10, ESSB-ST-U-007")
ax.axhline(25, color=C["grey"], lw=1.0, ls=":", label="25 yr: IADC Rev. 4, ISO 24113 (as O1 Ch. 19)")
ax.legend(fontsize=6.8, loc="upper right")
ax.set_xticks(range(len(vals)))
ax.set_xticklabels(labels, fontsize=6.6)
ax.set_ylabel("Years after end of mission")
c.save(fig, "fig_l2_4_3_limits")
