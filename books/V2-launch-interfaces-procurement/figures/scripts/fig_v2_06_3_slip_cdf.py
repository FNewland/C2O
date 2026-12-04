#!/usr/bin/env python3
"""Fig 6.3 -- launch delay distribution from the readiness/rebooking Monte Carlo (analysis/ch06_results.json)."""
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

r = json.loads((AN / "ch06_results.json").read_text())
x = r["C.cdf_x"]["value"]
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.plot(x, r["C.cdf_L4"]["value"], color=C["red"], lw=1.6, label="spacecraft planned ready at L-4 M")
ax.plot(x, r["C.cdf_L6"]["value"], color=C["blue"], lw=1.6, label="spacecraft planned ready at L-6 M")
ax.axhline(0.8, color=C["grey"], lw=0.7, ls="--"); ax.text(15.8, 0.81, "P80", ha="right", fontsize=7, color=C["grey"])
ax.set_xlabel("Delay to launch from the booked date (months)"); ax.set_ylabel("Probability delay <= x")
ax.set_xlim(0, 16); ax.set_ylim(0, 1.02); ax.legend(frameon=False, fontsize=7.5, loc="lower right")
fig.savefig(OUT / "fig_v2_06_3_slip_cdf.png", dpi=200, bbox_inches="tight")
