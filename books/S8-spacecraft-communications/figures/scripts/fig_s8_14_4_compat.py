#!/usr/bin/env python3
"""Figure 14.4 - RF compatibility test configuration (schematic)."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
OUT = Path(__file__).resolve().parent.parent/"out"; OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 7.5, "figure.facecolor": "white"})
def box(ax, x, y, w, h, t, fc="#1f4e79", tc="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02", fc=fc, ec="#1f4e79", lw=0.6))
    ax.text(x+w/2, y+h/2, t, ha="center", va="center", color=tc, fontsize=7)
def arr(ax, a, b, t=None):
    ax.annotate("", b, a, arrowprops=dict(arrowstyle="->", lw=0.9))
    if t: ax.text((a[0]+b[0])/2, (a[1]+b[1])/2+0.08, t, ha="center", fontsize=6.3)
fig, ax = plt.subplots(figsize=(7.0, 3.2))
box(ax, 0.0, 1.6, 1.6, 0.8, "EOSAT-1 PFM or EM\nS-band transceiver\n+ UHF beacon")
box(ax, 2.3, 1.6, 1.7, 0.8, "Attenuators + Doppler/\nlevel simulator\n(5 deg to zenith levels)", fc="#e8eef5", tc="black")
box(ax, 4.7, 1.6, 2.1, 0.8, "Station modem/receiver\n(network's own unit or\nidentical spare)")
box(ax, 4.7, 0.2, 2.1, 0.8, "Mission control system\n(frames, packets, TC)", fc="#c55a11")
box(ax, 0.0, 0.2, 1.6, 0.8, "SigMF IQ recordings\n(smo_rfsim) for each rung", fc="#e8eef5", tc="black")
box(ax, 2.3, 0.2, 1.7, 0.8, "gr-satellites / SDR\ndecoder for UHF SID 11", fc="#e8eef5", tc="black")
arr(ax, (1.6, 2.15), (2.3, 2.15), "TM 2200 MHz")
arr(ax, (4.0, 2.15), (4.7, 2.15))
arr(ax, (4.7, 1.85), (4.0, 1.85)); arr(ax, (2.3, 1.85), (1.6, 1.85), "TC 2025 MHz")
arr(ax, (5.75, 1.6), (5.75, 1.0))
arr(ax, (1.6, 0.6), (2.3, 0.6)); arr(ax, (0.8, 1.0), (4.7, 1.75))
ax.set_xlim(-0.1, 6.9); ax.set_ylim(0, 2.6); ax.axis("off")
fig.tight_layout(); fig.savefig(OUT/"fig_s8_14_4_compat.png", dpi=200, bbox_inches="tight")
