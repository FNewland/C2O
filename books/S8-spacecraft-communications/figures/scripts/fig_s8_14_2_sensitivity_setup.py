#!/usr/bin/env python3
"""Figure 14.2 - conducted sensitivity test set-up with the level at each point (from ch14_test_uncertainty.json)."""
import json
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
HERE = Path(__file__).resolve().parent
OUT = HERE.parent/"out"; OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 7.5, "figure.facecolor": "white"})
boxes = [("Signal generator\nBPSK 4 kBd CLTUs\n(BCH coded)", -19.9), ("Cable\n2.0 dB", -21.9), ("Pad\n30 dB", -51.9),
         ("Pad\n30 dB", -81.9), ("Step attenuator\nset 43 dB", -124.9), ("Transceiver\nRX port (DUT)", None)]
fig, ax = plt.subplots(figsize=(7.0, 2.6))
w = 0.95
for i, (t, lvl) in enumerate(boxes):
    x = i*1.2
    fc = "#c55a11" if i == 5 else "#1f4e79"
    ax.add_patch(FancyBboxPatch((x, 0.9), w, 0.8, boxstyle="round,pad=0.02", fc=fc, ec="none"))
    ax.text(x+w/2, 1.3, t, ha="center", va="center", color="white", fontsize=7)
    if i < 5:
        ax.annotate("", (x+1.2, 1.3), (x+w, 1.3), arrowprops=dict(arrowstyle="->"))
        ax.text(x+w+0.125, 1.45, f"{lvl:.1f} dBm", ha="center", fontsize=6.5, rotation=90, va="bottom")
ax.add_patch(FancyBboxPatch((4.8, 0.05), 2.1, 0.55, boxstyle="round,pad=0.02", fc="#e8eef5", ec="#1f4e79", lw=0.6))
ax.text(5.85, 0.33, "OBC / EGSE: TC frames accepted,\nframe error rate counted", ha="center", va="center", fontsize=6.5)
ax.annotate("", (5.85, 0.6), (6.475, 0.9), arrowprops=dict(arrowstyle="->"))
ax.add_patch(FancyBboxPatch((0.0, 0.05), 2.3, 0.55, boxstyle="round,pad=0.02", fc="#e8eef5", ec="#1f4e79", lw=0.6))
ax.text(1.15, 0.33, "Power meter: calibrates generator\n+ cable at -21.9 dBm", ha="center", va="center", fontsize=6.5)
ax.set_xlim(-0.1, 7.2); ax.set_ylim(0, 2.3); ax.axis("off")
fig.tight_layout(); fig.savefig(OUT/"fig_s8_14_2_sensitivity_setup.png", dpi=200, bbox_inches="tight")
