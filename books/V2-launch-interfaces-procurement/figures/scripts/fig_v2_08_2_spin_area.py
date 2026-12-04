#!/usr/bin/env python3
"""Fig 8.2 -- spin-averaged sunlit cell area of stowed EOSAT-1 vs Sun angle (analysis/ch08_results.json)."""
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

r = json.loads((AN / "ch08_results.json").read_text())
cv = r["_curves"]
fig, ax = plt.subplots(figsize=(6.4, 3.3))
for k, c in (("x", C["purple"]), ("y", C["orange"]), ("z", C["blue"])):
    ax.plot(cv["theta_deg"], cv[k], color=c, lw=1.5, label=f"flat spin about body {k.upper()}")
ax.axhline(r["C.uniform_area"]["value"], color=C["grey"], ls="--", lw=1, label="uniform tumble, A/4")
ax.axhline(r["C.breakeven_area"]["value"], color=C["red"], ls=":", lw=1.2, label="break-even, 9.3 W beacon load")
ax.set_xlabel("Angle between spin axis (+axis) and Sun (deg)"); ax.set_ylabel("Mean sunlit cell area (m²)")
ax.set_xlim(0, 180); ax.set_xticks(range(0, 181, 30)); ax.set_ylim(0, 0.07)
ax.legend(frameon=False, fontsize=7, loc="lower center", ncol=2)
fig.savefig(OUT / "fig_v2_08_2_spin_area.png", dpi=200, bbox_inches="tight")
