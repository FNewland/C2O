"""appD_tms_overlap: frame overlap by payload on T-MicroSat-2 (WS1 scorecard.json, station.tms.overlap).
Re-plot of analysis/ws1_realdata/figures.py:fig_station in the series style."""
from _sr1 import *
import numpy as np
from matplotlib.patches import Patch
d = J("analysis/ws1_realdata/scorecard.json")
ov = d["station"]["tms"]["overlap"]
lab = {"v1_L3": "v1 L3 tuned", "v1_L3_slip": "v1 L3 + slip repair", "v1_L0": "v1 L0 blind",
       "rx2_g3ruh": "rx2 auto (g3ruh)", "rx2_g3ruh_slip": "rx2 auto + slip"}
rows = []
for k, l in lab.items():
    o = ov[k]["vs_best"]; rows.append((l + "\nvs gr-sat best run", o["a_only"], o["both"], o["b_only"]))
o = ov["ours_union"]["vs_union"]; rows.append(("all satlink-rx runs\nvs gr-sat 25-run union", o["a_only"], o["both"], o["b_only"]))
o = ov["ours_union"]["vs_594"]; rows.append(("all satlink-rx runs vs gr-sat\n594-config union (5.5.0)", o["a_only"], o["both"], o["b_only"]))
cols = [(TEAL, "satlink-rx only"), (GREEN, "both"), (MAG, "gr-satellites only")]
fig, ax = plt.subplots(figsize=(W, 3.3))
y = np.arange(len(rows))[::-1]
for yi, (l, a, b, c) in zip(y, rows):
    left = 0
    for v, (col, _) in zip((a, b, c), cols):
        if v:
            ax.barh(yi, v, left=left, color=col, height=0.62, edgecolor="white", linewidth=0.8)
            if v > 1: ax.text(left + v / 2, yi, str(v), ha="center", va="center", color="white", fontsize=7.5, fontweight="semibold")
        left += v
    ax.text(left + 0.6, yi, str(a + b + c), va="center", color=INK, fontsize=7.5)
ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], fontsize=7.5)
ax.tick_params(axis="y", length=0)
ax.set_xlim(0, 53); ax.set_xlabel("distinct verified frames")
ax.grid(axis="y", visible=False)
ax.legend(handles=[Patch(color=c, label=n) for c, n in cols], loc="upper center", bbox_to_anchor=(0.32, -0.16),
          ncol=3, handlelength=1.2, columnspacing=1.2)
fig.tight_layout()
save(fig, "appD_tms_overlap")
