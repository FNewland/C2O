#!/usr/bin/env python3
"""Fig 6.1 -- procurement routes and who carries which risk (diagram, no data)."""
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

fig, ax = plt.subplots(figsize=(7.2, 3.8))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
box(ax, 0.08, 0.5, 0.14, 0.14, "EOSAT-1\nteam\n(customer)", fc="#FDF2E9", ec=C["orange"])
routes = [(0.82, "Direct contract with launch provider\nCustomer holds: integration, dispenser purchase,\nmanifest risk on own slot"),
          (0.5, "Integrator / broker (dispenser + mission management)\nIntegrator holds: dispenser, launch-site support, re-manifest;\ncustomer holds: readiness, compliance, licences"),
          (0.18, "Sponsored programme (CSLI/ELaNa, Fly Your Satellite!, CSA)\nSponsor holds: price, launch contract, integration;\ncustomer holds: readiness, reviews, sponsor's schedule")]
for y, t in routes:
    box(ax, 0.515, y, 0.6, 0.2, t, fs=7.2)
    arrow(ax, 0.155, 0.5, 0.21, y)
    arrow(ax, 0.82, y, 0.87, 0.5)
box(ax, 0.935, 0.5, 0.12, 0.14, "Launch\nprovider", fc="#E8F6F3", ec=C["green"])
fig.savefig(OUT / "fig_v2_06_1_procurement_routes.png", dpi=200, bbox_inches="tight")
