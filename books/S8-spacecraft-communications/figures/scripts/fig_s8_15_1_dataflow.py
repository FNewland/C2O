#!/usr/bin/env python3
"""Figure 15.1 - data flow from RF design data to the licence application and to the MCS database (schematic)."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
OUT = Path(__file__).resolve().parent.parent/"out"; OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 7.5, "figure.facecolor": "white"})
def box(x, y, w, h, t, fc="#1f4e79", tc="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02", fc=fc, ec="#1f4e79", lw=0.6))
    ax.text(x+w/2, y+h/2, t, ha="center", va="center", color=tc, fontsize=7)
def arr(a, b):
    ax.annotate("", b, a, arrowprops=dict(arrowstyle="->", lw=0.9))
fig, ax = plt.subplots(figsize=(7.0, 3.4))
box(0.0, 1.3, 1.6, 0.9, "RF configuration\nttc.yaml, rfsim.yaml,\nground_stations.yaml")
box(0.0, 0.1, 1.6, 0.9, "Test results\npatterns, EIRP, sensitivity,\nspectra (Ch 14)", fc="#e8eef5", tc="black")
box(2.2, 0.7, 1.8, 0.9, "RF data sheet\n(Appendix B, generated\nby b_datasheet.py)", fc="#c55a11")
box(4.6, 2.0, 2.2, 0.75, "Licence data: ISED CPC-2-6-02,\nITU filing (frequencies,\nbandwidth, EIRP, PFD)")
box(4.6, 1.0, 2.2, 0.75, "RF user manual and\noperations data set\n(margins, RSSI, thresholds)")
box(4.6, 0.0, 2.2, 0.75, "MCS database and link\nprediction; station\nconfiguration files")
arr((1.6, 1.75), (2.2, 1.3)); arr((1.6, 0.55), (2.2, 1.0))
arr((4.0, 1.35), (4.6, 2.35)); arr((4.0, 1.15), (4.6, 1.35)); arr((4.0, 0.95), (4.6, 0.4))
ax.set_xlim(-0.1, 6.9); ax.set_ylim(-0.1, 2.85); ax.axis("off")
fig.tight_layout(); fig.savefig(OUT/"fig_s8_15_1_dataflow.png", dpi=200, bbox_inches="tight")
