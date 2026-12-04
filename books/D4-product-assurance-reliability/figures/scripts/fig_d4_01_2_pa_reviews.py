#!/usr/bin/env python3
"""Figure 1.2: PA deliverables against the ECSS review sequence for EOSAT-1, from
analysis/data/pa_deliverables.yaml."""
from d4_fig_common_ch01_04 import COLORS, VOL, save
import matplotlib.pyplot as plt
import yaml

d = yaml.safe_load((VOL / "analysis/data/pa_deliverables.yaml").read_text(encoding="utf-8"))
revs = d["reviews"]; items = d["deliverables"]
col = {"P": COLORS["band"], "U": COLORS["accent_6"], "F": COLORS["accent_2"]}
tcol = {"P": COLORS["ink"], "U": "white", "F": "white"}
fig, ax = plt.subplots(figsize=(9.2, 5.0))
for i, it in enumerate(items):
    y = len(items) - 1 - i
    for j, r in enumerate(revs):
        s = it["slots"].get(r)
        if s:
            ax.add_patch(plt.Rectangle((j + 0.08, y + 0.12), 0.84, 0.76, fc=col[s], ec=COLORS["grey_light"], lw=0.6))
            ax.text(j + 0.5, y + 0.5, s, ha="center", va="center", fontsize=8, color=tcol[s], fontweight="semibold")
    # thin line linking the first and last slot
    js = [j for j, r in enumerate(revs) if r in it["slots"]]
    ax.plot([min(js) + 0.5, max(js) + 0.5], [y + 0.5, y + 0.5], color=COLORS["grey_light"], lw=0.8, zorder=0)
ax.set_xlim(0, len(revs)); ax.set_ylim(0, len(items))
ax.set_xticks([j + 0.5 for j in range(len(revs))]); ax.set_xticklabels(revs)
ax.set_yticks([len(items) - 1 - i + 0.5 for i in range(len(items))])
ax.set_yticklabels([it["name"] for it in items], fontsize=8)
ax.xaxis.tick_top(); ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.grid(False)
ax.text(0, -0.55, "P preliminary   U updated   F final or as-built", fontsize=7.5, color=COLORS["grey"])
save(fig, "fig_d4_01_2_pa_reviews")
