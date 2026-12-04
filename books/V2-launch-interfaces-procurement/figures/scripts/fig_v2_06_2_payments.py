#!/usr/bin/env python3
"""Fig 6.2 -- EOSAT-1 launch milestones and payments (data: analysis/ch06_results.json)."""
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

p = json.loads((AN / "ch06_results.json").read_text())["B.payments"]["value"]
fig, ax = plt.subplots(figsize=(7.2, 3.4))
m = [x[1] for x in p]; amt = [x[2] / 1e3 for x in p]; cum = [x[3] / 1e3 for x in p]
ax.bar(m, amt, width=0.7, color=C["sky"], label="milestone payment")
ax.step([-16] + m + [1], [0] + cum + [cum[-1]], where="post", color=C["blue"], lw=1.5, label="cumulative paid")
short = ["LSA\nsignature", "Kick-off /\nICD issue 1", "Range-safety\nsubmission", "Licences +\nshipment", "Launch"]
for x, a, lab in zip(m, amt, short):
    ax.text(x, a + 6, lab, ha="center", fontsize=7)
ax.set_xlim(-16.5, 1.5); ax.set_ylim(0, 330)
ax.set_xlabel("Months relative to launch (L)"); ax.set_ylabel("US$ thousand (assumed price 300k)")
ax.legend(frameon=False, fontsize=7.5, loc="upper left")
fig.savefig(OUT / "fig_v2_06_2_payments.png", dpi=200, bbox_inches="tight")
