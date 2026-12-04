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

"""Fig 10.3: weighted trade matrix for the imager's cold-survival problem (table figure)."""
t = load("ch10_vardevice.json")["trade"]
crit = [c[0] for c in t["criteria"]]; w = [c[1] for c in t["criteria"]]
opts = list(t["options"])
cells = [[str(s) for s in t["options"][o]] + [f"{t['totals'][o]:.2f}", f"{t['totals_power_heavy'][o]:.2f}"] for o in opts]
short = {"cold survival margin": "cold\nsurvival", "hot FPA margin": "hot FPA\nmargin", "mass": "mass", "orbit-average power": "orbit-avg\npower", "TRL / heritage": "TRL /\nheritage", "verification cost": "verif.\ncost"}
cols = [f"{short[c]}\n(w {wi:.2f})" for c, wi in zip(crit, w)] + ["weighted\ntotal", "power-heavy\nweights"]
fig, ax = plt.subplots(figsize=(7.4, 2.9)); ax.axis("off")
tb = ax.table(cellText=cells, rowLabels=opts, colLabels=cols, loc="center", cellLoc="center")
tb.auto_set_font_size(False); tb.set_fontsize(7); tb.scale(1, 2.3)
best = max(opts, key=lambda o: t["totals"][o])
for (r, c), cell in tb.get_celld().items():
    cell.set_edgecolor("0.75")
    if r == 0:
        cell.set_facecolor("#E8EEF4")
    if r > 0 and opts[r - 1] == best:
        cell.set_facecolor("#E6F2EA")
save(fig, "fig_S2_10_3_trade.png")
