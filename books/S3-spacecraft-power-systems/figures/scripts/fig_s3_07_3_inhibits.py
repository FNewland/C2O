#!/usr/bin/env python3
"""Fig. 7.3 -- inhibit scheme from battery to loads, as the series baseline defines it (V2 extension X2
and V2 Chapter 10): RBF pin in series with three separation switches, SW-A and SW-B in the positive
line and SW-C in the battery return; single return-to-chassis link on the load side of SW-C;
separation timer on the switchable lines (CDS 14.1 sect. 2.3; EOSAT-1 manual 01_eps.md sect. 2.5).
Schematic. Revised 2026-12-15 (the first draft showed two deployment switches, both in the positive line)."""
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


def line(ax, xs, ys):
    ax.plot(xs, ys, color=INK, lw=1)


fig, ax = plt.subplots(figsize=(9.6, 4.4))
ax.set_xlim(0, 14.6); ax.set_ylim(0, 6.2); ax.axis("off")
# battery and arrays
box(ax, 0.1, 1.5, 1.8, 2.6, "BPX battery\n8S-1P\ncell CID, vent", BAND)
box(ax, 0.1, 4.6, 1.8, 0.8, "arrays + MPPT", BAND)
# positive line: RBF, SW-A, SW-B
ax.text(2.0, 3.95, "+", fontsize=10)
arr(ax, 1.9, 3.7, 2.6, 3.7)
box(ax, 2.6, 3.2, 1.4, 1.0, "RBF\npin", ec=ORANGE)
line(ax, [4.0, 4.5], [3.7, 3.7])
line(ax, [1.9, 4.5, 4.5], [5.0, 5.0, 3.7])       # array joins upstream of SW-A (V2-DR-12 placement)
ax.plot([4.5], [3.7], "o", color=INK, ms=3)
arr(ax, 4.5, 3.7, 5.0, 3.7)
box(ax, 5.0, 3.2, 1.5, 1.0, "SW-A\n(positive)", ec=ORANGE)
arr(ax, 6.5, 3.7, 7.0, 3.7)
box(ax, 7.0, 3.2, 1.5, 1.0, "SW-B\n(positive)", ec=ORANGE)
arr(ax, 8.5, 3.7, 9.6, 3.7)
# EPS / PDM
box(ax, 9.6, 1.5, 1.8, 2.7, "EPS / PDM\nbus", BAND)
# return line with SW-C
ax.text(2.0, 2.05, "\u2212", fontsize=10)
arr(ax, 9.6, 1.9, 6.5, 1.9)
box(ax, 5.0, 1.4, 1.5, 1.0, "SW-C\n(return)", ec=ORANGE)
arr(ax, 5.0, 1.9, 1.9, 1.9)
# chassis link on the load side of SW-C
line(ax, [8.6, 8.6], [1.9, 0.9])
ax.plot([8.6], [1.9], "o", color=INK, ms=3)
for i, w in enumerate((0.5, 0.33, 0.16)):
    line(ax, [8.6 - w / 2, 8.6 + w / 2], [0.9 - 0.1 * i, 0.9 - 0.1 * i])
ax.text(8.95, 0.8, "single return-to-chassis link,\nload side of SW-C", fontsize=7.5, va="center")
# loads
arr(ax, 11.4, 3.9, 12.1, 4.9); box(ax, 12.1, 4.5, 2.3, 0.8, "OBC + RX\n(unswitchable)")
arr(ax, 11.4, 3.3, 12.1, 3.3); box(ax, 12.1, 2.9, 2.3, 0.8, "switchable lines\n(timer-inhibited)")
arr(ax, 11.4, 2.3, 12.1, 1.9); box(ax, 12.1, 1.3, 2.3, 1.0, "TX line\n(OBC timer: software,\nnot an inhibit)")
box(ax, 0.1, 0.2, 5.6, 0.7, "separation timer: 30 min on the switchable lines", ec=ORANGE)
ax.text(0.2, 5.95, "Inhibits (orange): RBF pin in series with three separation switches, two in the positive line and one in the return;",
        fontsize=8)
ax.text(0.2, 5.65, "placed after the junction of battery and array, they cut both sources (series baseline: V2 extension X2, V2-DR-12).",
        fontsize=8)
fig.savefig(VOL / "figures/out/fig_s3_07_3_inhibits.png", dpi=200, bbox_inches="tight")
