#!/usr/bin/env python3
"""Fig 7.2 -- EOSAT-1 hazards: severity against achieved control (analysis/ch07_results.json)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
AN = HERE.parents[1] / "analysis"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white", "axes.facecolor": "white",
                     "savefig.facecolor": "white"})
C = {"blue": "#0072B2", "orange": "#E69F00", "green": "#009E73", "red": "#D55E00",
     "purple": "#CC79A7", "sky": "#56B4E9", "grey": "#666666", "yellow": "#F0E442"}


def box(ax, x, y, w, h, text, fc="#EAF2F8", ec="#0072B2", fs=8.5):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.02",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, wrap=True)


def arrow(ax, x0, y0, x1, y1, text=None, color="#444444"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=color, lw=1.0))
    if text:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, text, fontsize=7.5, color=color, ha="center", va="bottom")

mat = json.loads((AN / "ch07_results.json").read_text())["D.matrix"]["value"]
cols = ["0 (single barrier)", "1 fault", "2 faults", "design for\nminimum risk", "procedural\ncontrol"]
rows = ["catastrophic", "critical", "marginal"]
fig, ax = plt.subplots(figsize=(7.2, 3.8))
req = {"catastrophic": 2, "critical": 1, "marginal": 0}
for r, sev in enumerate(rows):
    for c in range(len(cols)):
        if c <= 2:
            fc = "#E8F6F3" if c >= req[sev] else "#FDEDEC"
        elif c == 3:
            fc = "#E8F6F3"
        else:
            fc = {"catastrophic": "#FDEDEC", "critical": "#FEF5E7", "marginal": "#E8F6F3"}[sev]
        ax.add_patch(plt.Rectangle((c, 2 - r), 1, 1, fc=fc, ec="white", lw=2))
cnt = {}
for name, sev, ctl in mat:
    c = ctl if isinstance(ctl, int) else (3 if ctl.startswith("design") else 4)
    r = rows.index(sev)
    k = (r, c); n = cnt.get(k, 0); cnt[k] = n + 1
    import textwrap
    ax.text(c + 0.5, 2 - r + 0.78 - 0.36 * n, textwrap.fill(name, 18), ha="center", va="center", fontsize=6.8)
ax.set_xlim(0, 5); ax.set_ylim(0, 3)
ax.set_xticks([i + 0.5 for i in range(5)]); ax.set_xticklabels(cols, fontsize=7.5)
ax.set_yticks([2.5, 1.5, 0.5]); ax.set_yticklabels(rows)
ax.set_xlabel("Fault tolerance achieved, or type of control"); ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
fig.savefig(OUT / "fig_v2_07_2_hazard_matrix.png", dpi=200, bbox_inches="tight")
