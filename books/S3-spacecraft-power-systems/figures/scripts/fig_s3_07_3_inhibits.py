#!/usr/bin/env python3
"""Fig. 7.3 -- inhibit scheme from battery to loads: RBF and deployment switches in the power path,
separation timer on the RF inhibits (CDS 14.1 sect. 2.3; EOSAT-1 manual 01_eps.md sect. 2.5). Schematic."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8.5, "figure.facecolor": "white"})
INK, BAND, ORANGE = "#1f1f1f", "#e8eef5", "#c55a11"


def box(ax, x, y, w, h, t, fc="white", ec=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06", fc=fc, ec=ec, lw=1))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8)


def arr(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", lw=1, color=INK))


fig, ax = plt.subplots(figsize=(9.0, 3.6))
ax.set_xlim(0, 13.4); ax.set_ylim(0, 5); ax.axis("off")
box(ax, 0.1, 2.0, 1.8, 1.2, "BPX battery\n8S-1P\ncell CID, vent", BAND)
arr(ax, 1.8, 2.6, 2.5, 2.6)
box(ax, 2.5, 2.1, 1.5, 1.0, "RBF\nswitch", ec=ORANGE)
arr(ax, 4.0, 2.6, 4.6, 2.6)
box(ax, 4.6, 2.1, 1.7, 1.0, "deployment\nswitch 1", ec=ORANGE)
arr(ax, 6.3, 2.6, 6.9, 2.6)
box(ax, 6.9, 2.1, 1.7, 1.0, "deployment\nswitch 2", ec=ORANGE)
arr(ax, 8.6, 2.6, 9.2, 2.6)
box(ax, 9.2, 2.0, 1.6, 1.2, "EPS / PDM\nbus", BAND)
arr(ax, 10.8, 3.0, 11.3, 3.8); box(ax, 11.3, 3.5, 2.0, 0.8, "OBC + RX\n(unswitchable)")
arr(ax, 10.8, 2.6, 11.3, 2.6); box(ax, 11.3, 2.2, 2.0, 0.8, "switchable lines\n(timer-inhibited)")
arr(ax, 10.8, 2.2, 11.3, 1.2); box(ax, 11.3, 0.8, 2.0, 0.8, "TX line\n(RF inhibits)")
box(ax, 6.9, 0.3, 3.5, 1.0, "separation timer 30 min\n+ RF inhibits on the TX path", ec=ORANGE)
arr(ax, 10.4, 0.8, 11.3, 1.0)
ax.text(0.2, 4.6, "Power-path inhibits (orange): battery isolated from every load until separation;", fontsize=8)
ax.text(0.2, 4.25, "charging from the arrays inhibited by the same switches; RF needs further independent inhibits.", fontsize=8)
fig.savefig(VOL / "figures/out/fig_s3_07_3_inhibits.png", dpi=200, bbox_inches="tight")
