"""Figure 9.3 - on-board clock offset over three days (analysis/ch09_clock_budget.py)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
ANA = VOL / "analysis"
for f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
                     "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#dddddd", "grid.linewidth": 0.5,
                     "figure.facecolor": "white", "axes.facecolor": "white"})
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]

d = json.loads((ANA / "results_ch09_clock.json").read_text())["timeline"]
t, o, s = d["t_h"], d["offset_s"], d["state"]
fig, ax = plt.subplots(figsize=(6.6, 3.4))
ax.plot(t, o, color=C[0], lw=1.6)
bands = [(0, 30, "GROUND", "#eef3f8"), (30, 42, "GPS", "#eaf4ea"), (42, 66, "HOLDOVER", "#fdf0e6"),
         (66, 72, "GROUND", "#eef3f8")]
for a, b, lab, col in bands:
    ax.axvspan(a, b, color=col, zorder=0)
    ax.text((a + b) / 2, 1.42, lab, ha="center", fontsize=8, color="#333333")
ax.axhline(1.0, color=C[1], lw=0.9, ls="--")
ax.text(1, 1.03, "1 s clock-event threshold", color=C[1], fontsize=8)
ax.set_xlim(0, 72); ax.set_ylim(-0.05, 1.55)
ax.set_xlabel("Time since ground set (h)"); ax.set_ylabel("ONBOARD minus true time (s)")
fig.tight_layout()
fig.savefig(OUT / "fig_S6_09_3_offset_timeline.png", dpi=200)
