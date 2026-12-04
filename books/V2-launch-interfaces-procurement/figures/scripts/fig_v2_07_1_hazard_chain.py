#!/usr/bin/env python3
"""Fig 7.1 -- hazard -> cause -> control -> verification chain (diagram, no data)."""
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

fig, ax = plt.subplots(figsize=(7.2, 2.9))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
cols = [("Hazard", "Inadvertent RF\nemission before\n45 min", "#FDEDEC", C["red"]),
        ("Causes", "switch fails closed;\nRBF missing;\nsoftware fault;\nswitch bounce", "#FDF2E9", C["orange"]),
        ("Controls", "SW-A, SW-B, SW-C\nin power path (X2);\nRBF until close-out;\ntimer (not counted)", "#EAF2F8", C["blue"]),
        ("Verifications", "inhibit test during\nrandom vibration;\nDITL test;\nfit-check inspection", "#E8F6F3", C["green"]),
        ("Closure", "evidence in safety\ndata package;\nrange sign-off", "#F4ECF7", C["purple"])]
for i, (h, t, fc, ec) in enumerate(cols):
    x = 0.1 + i * 0.2
    ax.text(x, 0.92, h, ha="center", fontsize=9, weight="bold")
    box(ax, x, 0.5, 0.17, 0.6, t, fc=fc, ec=ec, fs=7.8)
    if i < 4:
        arrow(ax, x + 0.087, 0.5, x + 0.113, 0.5)
fig.savefig(OUT / "fig_v2_07_1_hazard_chain.png", dpi=200, bbox_inches="tight")
