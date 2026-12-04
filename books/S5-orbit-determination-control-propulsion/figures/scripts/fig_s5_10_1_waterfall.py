"""Figure 10.1: EOSAT-1 Delta-v budget waterfall against capability (analysis/ch10_budget.py)."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
sys.path.insert(0, str(VOL / "analysis"))
import numpy as np
import matplotlib.pyplot as plt
from c2o_core.plotting import apply_style, save, COLORS
apply_style()
OUT = VOL / "figures" / "out"
def J(name):
    return json.loads((VOL / "analysis" / f"{name}_out.json").read_text())
b = J("ch10_budget")
labels = ["Drag make-up\n2 yr", "SMA/LTAN\nbiasing", "CAM\n6 events", "Commiss.\n+ cal.", "e control", "Disposal\n513→390 km", "Margin\n5 %", "Reserve\n10 %"]
vals = list(b["lines"].values()) + [b["margin5"], b["reserve10"]]
fig, ax = plt.subplots(figsize=(7.6, 4.3))
cum = 0
for i, (l, v) in enumerate(zip(labels, vals)):
    c = COLORS["accent"] if i < 6 else COLORS["accent_5"]
    ax.bar(i, v, bottom=cum, color=c, edgecolor=COLORS["ink"], lw=0.5, width=0.7)
    ax.text(i, cum + v + 0.8, f"{v:.2f}", ha="center", fontsize=8)
    cum += v
ax.bar(8, cum, color=COLORS["grey"], width=0.7, edgecolor=COLORS["ink"], lw=0.5)
ax.text(8, cum + 0.8, f"{cum:.1f}", ha="center", fontsize=8, weight="semibold")
for cap, lab, ls in ((b["cap_mean_isp"], "capability, mean Isp", "-"), (b["cap_blowdown"], "capability, blowdown", "--"),
                     (b["cap_blowdown_5g_floor"], "blowdown with 5 g floor", ":")):
    ax.axhline(cap, color=COLORS["accent_2"], ls=ls, lw=1.3, label=f"{lab} {cap:.1f} m/s")
ax.legend(loc="upper left", fontsize=8)
ax.set_xticks(range(9)); ax.set_xticklabels(labels + ["Total"], fontsize=7, rotation=30, ha="right")
ax.set_ylabel("Δv (m/s)"); ax.set_ylim(0, 85); ax.grid(axis="x", visible=False)
save(fig, "fig_s5_10_1_waterfall", OUT, strict=False)
