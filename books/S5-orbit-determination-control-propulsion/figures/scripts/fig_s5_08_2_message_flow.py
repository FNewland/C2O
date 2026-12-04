#!/usr/bin/env python3
"""Figure 8.2: orbit-product message flow between the EOSAT-1 operator, the screening service and the
ground segment (schematic, from CCSDS 502.0-B-3 message roles and the screening handbook's process).
Output: figures/out/fig_s5_08_2_message_flow.png (200 dpi)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "figure.facecolor": "white"})
fig, ax = plt.subplots(figsize=(7.0, 4.0))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")


def box(x, y, w, h, text, fc="#e8eef5", ec="#1f4e79"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.2)


def arrow(x1, y1, x2, y2, text, tx, ty, color="#1f1f1f"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color=color, lw=1.0))
    ax.text(tx, ty, text, ha="center", va="center", fontsize=7.0, color=color)


box(3.9, 2.2, 2.2, 1.6, "EOSAT-1 flight\ndynamics: OD (Ch 7),\npredictions,\nmanoeuvre plans", fc="#fdf0e6", ec="#c55a11")
box(7.9, 4.1, 2.0, 1.3, "Screening service\n(18 SDS / TraCSS)")
box(7.9, 0.5, 2.0, 1.3, "Public catalogue\n(GP data:\nTLE / OMM)")
box(0.1, 4.1, 2.0, 1.3, "Ground stations:\npass and antenna\npredictions")
box(0.1, 0.5, 2.0, 1.3, "Spacecraft:\non-board\npropagator")
arrow(6.1, 3.6, 7.9, 4.8, "OEM + covariance (72 h);\nOPM / OCM with manoeuvre", 6.8, 4.75)
arrow(7.9, 4.35, 6.1, 3.3, "CDM", 7.25, 3.55, color="#c55a11")
arrow(7.9, 1.2, 6.1, 2.4, "TLE / OMM\n(a priori, check)", 7.2, 1.35)
arrow(3.9, 3.6, 2.1, 4.8, "OEM or OMM,\npass predictions", 3.2, 4.75)
arrow(3.9, 2.6, 2.1, 1.5, "state-vector TC\n(0x0231-0x0236)", 3.25, 1.6)
arrow(2.1, 0.9, 3.9, 2.25, "GPS PVT,\nHK SID 12", 3.5, 0.75)
fig.tight_layout()
fig.savefig(VOL / "figures" / "out" / "fig_s5_08_2_message_flow.png", dpi=200)
