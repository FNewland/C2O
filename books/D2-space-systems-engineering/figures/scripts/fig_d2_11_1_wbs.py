#!/usr/bin/env python3
"""Figure 11.1: EOSAT-1 product-oriented WBS with the X-06 bottom-up values (kCAD 2025)."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, save, COLORS, SERIES, plt  # noqa: E402
apply_style()
AN = HERE.parents[1] / "analysis"
r = json.load(open(AN / "ch11_results.json"))["11A_wbs"]
fig, ax = plt.subplots(figsize=(10, 4.4)); ax.axis("off")
def box(x, y, t, w=1.55, c=COLORS["band"]):
    ax.add_patch(plt.Rectangle((x - w / 2, y - 0.28), w, 0.56, fc=c, ec=COLORS["grey"], lw=0.7))
    ax.text(x, y, t, ha="center", va="center", fontsize=7.6)
box(5, 3, f"0 EOSAT-1 project\n{r['total']:.0f} kCAD", w=2.0, c="#dbe5f1")
lvl1 = [("1 Management,\nSE, PA", 0.9), ("2 Space segment", 3.4), ("3 Launch\nservices", 5.9), ("4 Ground\nsegment", 7.6), ("5 Operations", 9.3)]
keys = list(r["roll"].keys())
vals1 = [r["roll"][keys[0]], r["space_segment"], r["roll"][keys[5]], r["roll"][keys[6]], r["roll"][keys[7]]]
for (t, x), v in zip(lvl1, vals1):
    ax.plot([5, x], [2.72, 2.08], color=COLORS["grey"], lw=0.7)
    box(x, 1.8, f"{t}\n{v:.0f}")
sub = [("2.1 Platform", keys[1], 1.6), ("2.2 Payload", keys[2], 3.0), ("2.3 Flight\nsoftware", keys[3], 4.4), ("2.4 AIT", keys[4], 5.8)]
for t, k, x in sub:
    ax.plot([3.4, x], [1.52, 0.88], color=COLORS["grey"], lw=0.7)
    box(x, 0.6, f"{t}\n{r['roll'][k]:.0f}", w=1.25, c="#f2f2f2")
ax.text(1.6, -0.05, "structure, EPS, OBDH, AOCS,\nTT&C, thermal, harness, propulsion", ha="center", va="top", fontsize=7, color=COLORS["grey"])
ax.set_xlim(0, 10.2); ax.set_ylim(-0.6, 3.4)
save(fig, "fig_d2_11_1_wbs", HERE.parent / "out", strict=False)
