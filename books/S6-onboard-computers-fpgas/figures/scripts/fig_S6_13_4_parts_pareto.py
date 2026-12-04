"""Figure 13.4: contributions to the parts-count failure rate of one EOSAT-1 OBC board
(MIL-HDBK-217F Notice 2, space-flight environment; analysis/results_ch13_parts.json)."""
from s6_ch12_14_style import apply, save, C, ANALYSIS
import matplotlib.pyplot as plt
import json
apply()
r = json.loads((ANALYSIS / "results_ch13_parts.json").read_text())
rows = r["rows"][:12]
fig, ax = plt.subplots(figsize=(7.0, 3.6))
names = [x["part"].split(" (")[0][:38] for x in rows][::-1]
vals = [x["lambda"] * 1e3 for x in rows][::-1]
ax.barh(range(len(rows)), vals, color=C["blue"])
for i, v in enumerate(vals):
    ax.text(v + 5, i, f"{v:.0f}", va="center", fontsize=6.5)
ax.set_yticks(range(len(rows))); ax.set_yticklabels(names, fontsize=6.8)
ax.set_xlabel("failure rate contribution (FIT)")
ax.set_title(f"Total {r['FIT']:.0f} FIT for one OBC board (12 largest contributors shown)", fontsize=8.5)
save(fig, "fig_S6_13_4_parts_pareto")
