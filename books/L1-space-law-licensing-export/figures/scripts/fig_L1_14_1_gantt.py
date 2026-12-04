#!/usr/bin/env python3
"""Figure 14.1: EOSAT-1 regulatory Gantt from Phase B to the five-year disposal limit.
Data: analysis/ch14_compliance_case.json (gantt, milestones)."""
import datetime as dt
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
for _p in list(Path(__file__).resolve().parents[4].glob("design/docs/assets/fonts/Montserrat-*.ttf")) + list(Path.home().glob(".fonts/Montserrat-*.ttf")):
    font_manager.fontManager.addfont(str(_p))
import matplotlib.dates as mdates

V = Path(__file__).resolve().parents[2]
c = json.loads((V / "analysis" / "ch14_compliance_case.json").read_text())
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "font.size": 7.5, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
colors = {"Programme": "0.55", "ITU": "#6a3d9a", "ISED": "#1f4e79", "RSSSA": "#2e7d32", "Export": "#8c6d1f", "Debris": "#c55a11"}
rows = c["gantt"]
fig, ax = plt.subplots(figsize=(6.6, 4.6))
f = dt.date.fromisoformat
for i, r in enumerate(rows):
    s, e = f(r["start"]), f(r["end"])
    ax.barh(i, (e - s).days, left=s, color=colors[r["lane"]], height=0.55, alpha=0.85)
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([f"{r['lane']}: {r['label']}" for r in rows])
ax.invert_yaxis()
for k, ha in (("PDR", "right"), ("CDR", "left"), ("T-0", "center"), ("ELR", "center")):
    x = f(c["milestones"][k])
    ax.axvline(x, color="0.25", lw=0.7, ls=":")
    ax.text(x, -0.9, k, ha=ha, fontsize=7)
ax.xaxis.set_major_locator(mdates.YearLocator(2)); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.set_xlim(dt.date(2019, 6, 1), dt.date(2034, 1, 1))
ax.set_axisbelow(True)
ax.grid(axis="x", color="0.92", lw=0.6)
fig.tight_layout()
out = V / "figures" / "out" / "fig_L1_14_1_gantt.png"
fig.savefig(out, dpi=200)
print(out)
