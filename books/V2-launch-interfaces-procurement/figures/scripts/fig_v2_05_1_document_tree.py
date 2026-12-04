#!/usr/bin/env python3
"""Fig 5.1 -- the launch documentation set as a tree (diagram, no data)."""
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

fig, ax = plt.subplots(figsize=(7.8, 4.4))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
box(ax, 0.5, 0.92, 0.42, 0.09, "Launch service agreement\n(with user's guide as applicable document)", fc="#FDF2E9", ec=C["orange"])
box(ax, 0.17, 0.72, 0.32, 0.09, "Rideshare / dispenser user's guide\n(requirements: IRD role)")
box(ax, 0.70, 0.72, 0.32, 0.09, "Mission ICD (signed by both sides)\nlauncher/integrator <-> EOSAT-1", fc="#E8F6F3", ec=C["green"])
box(ax, 0.12, 0.48, 0.21, 0.10, "Spacecraft IDD\n(EOSAT-1 side:\nmass, CG, pinout, RF)")
box(ax, 0.37, 0.48, 0.21, 0.10, "Compliance matrix\n(one line per clause,\nmethod A/T/I/D)")
box(ax, 0.62, 0.48, 0.21, 0.10, "Safety data package\n(hazard reports,\n91-710 compliance)")
box(ax, 0.87, 0.48, 0.21, 0.10, "Licensing and\nregistration evidence\n(App. F, 18 SDS)")
box(ax, 0.25, 0.24, 0.30, 0.09, "Verification evidence\n(test reports, analyses, VCD)")
box(ax, 0.68, 0.24, 0.34, 0.09, "Readiness certificates and\nas-measured mass (campaign)")
box(ax, 0.5, 0.05, 0.42, 0.08, "Hand-over: separation state vector -> operations (Ch 13)", fc="#F4ECF7", ec=C["purple"])
arrow(ax, 0.42, 0.875, 0.22, 0.765); arrow(ax, 0.58, 0.875, 0.68, 0.765)
arrow(ax, 0.335, 0.72, 0.535, 0.72); ax.text(0.435, 0.735, "flows down", fontsize=7.5, ha="center")
for x in (0.12, 0.37, 0.62, 0.87):
    arrow(ax, 0.70, 0.675, x, 0.53)
arrow(ax, 0.37, 0.43, 0.27, 0.285); arrow(ax, 0.62, 0.43, 0.68, 0.285); arrow(ax, 0.87, 0.43, 0.74, 0.285)
arrow(ax, 0.12, 0.43, 0.22, 0.285)
arrow(ax, 0.25, 0.195, 0.42, 0.09); arrow(ax, 0.68, 0.195, 0.58, 0.09)
fig.savefig(OUT / "fig_v2_05_1_document_tree.png", dpi=200, bbox_inches="tight")
