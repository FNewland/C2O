#!/usr/bin/env python3
"""Fig 5.2 -- EOSAT-1 launch deliverables against L-x months (data: analysis/ch05_results.json)."""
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

d = json.loads((AN / "ch05_results.json").read_text())["deliverables"]["value"]
fig, ax = plt.subplots(figsize=(7.2, 3.9))
col = {"A": C["grey"], "RPUG G-3": C["blue"], "RPUG G-3 / 9.5.7": C["blue"], "X7": C["green"]}
for i, (name, m, src) in enumerate(reversed(d)):
    ax.plot(m, i, "o", color=col[src], ms=6)
    ax.text(m + 0.25, i, name, va="center", fontsize=7.3)
ax.set_yticks([]); ax.spines["left"].set_visible(False)
ax.set_xlim(-16, 9.5); ax.set_xticks(range(-16, 1, 2))
ax.set_xlabel("Months relative to launch (L)")
ax.axvline(0, color="k", lw=0.8)
for s, c in (("guide clause (RPUG Table G-3, 9.5.7)", C["blue"]), ("campaign extension X7", C["green"]), ("planning assumption", C["grey"])):
    ax.plot([], [], "o", color=c, label=s)
ax.legend(loc="lower left", fontsize=7, frameon=False)
fig.savefig(OUT / "fig_v2_05_2_deliverables.png", dpi=200, bbox_inches="tight")
