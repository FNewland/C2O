#!/usr/bin/env python3
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})
def load(n):
    return json.loads((ROOT / "analysis" / n).read_text())
def save(fig, name):
    fig.tight_layout()
    fig.savefig(ROOT / "figures/out" / name, dpi=200, facecolor="white")
"""Fig 11.1: EOSAT-1 design-case matrix (table figure; definitions in analysis/ch11_cases.py)."""
c = load("ch11_cases.json")
rows = [
    ["HOT-OP", "hot 1414/0.35/261", "−31.2°", "nadir", "imaging, cooler, TX", "EOL", "energy-conserving", f"{c['HOT-OP']['p_int_w']:.1f}"],
    ["HOT-OP-B", "hot 1414/0.35/261", "−31.2°", "nadir", "imaging, cooler, TX", "BOL", "energy-conserving", f"{c['HOT-OP-B']['p_int_w']:.1f}"],
    ["COLD-OP", "cold 1322/0.25/218", "−20.8°", "nadir", "nominal, cooler off", "BOL", "simulator (MPP)", f"{c['COLD-OP']['p_int_w']:.1f}"],
    ["SAFE-C", "cold 1322/0.25/218", "−20.8°", "+X to Sun", "safe: OBC, RX, AOCS", "BOL", "simulator (MPP)", f"{c['SAFE-C']['p_int_w']:.1f}"],
    ["SURV-ON", "cold 1322/0.25/218", "−20.8°", "tumbling", "OBC + RX, heater lines on", "BOL", "simulator (MPP)", f"{c['SURV-ON']['p_int_w']:.1f}"],
    ["SURV-OFF", "cold 1322/0.25/218", "−20.8°", "tumbling", "OBC + RX, heater lines off", "BOL", "simulator (MPP)", f"{c['SURV-OFF']['p_int_w']:.1f}"],
]
cols = ["case", "environment\nS (W/m²)/a/OLR", "β", "attitude", "dissipation", "optical\nprops", "array\nextraction", "P_int\n(W)"]
fig, ax = plt.subplots(figsize=(7.6, 2.6)); ax.axis("off")
tb = ax.table(cellText=rows, colLabels=cols, loc="center", cellLoc="center")
tb.auto_set_font_size(False); tb.set_fontsize(7); tb.scale(1, 1.9)
for (r, k), cell in tb.get_celld().items():
    cell.set_edgecolor("0.75")
    if r == 0:
        cell.set_facecolor("#E8EEF4")
    elif rows[r - 1][0].startswith("HOT"):
        cell.set_facecolor("#FBEDE6")
    else:
        cell.set_facecolor("#E9F1F8")
tb.auto_set_column_width(list(range(len(cols))))
save(fig, "fig_S2_11_1_cases.png")
