#!/usr/bin/env python3
"""Figure 10.1 -- EOSAT-1 power distribution: array channels, battery, the
proposed battery-side fuse and main-bus limiter, and the nine PDM lines
with their configured trip levels. Data: simulation.yaml eps.overcurrent,
eps.yaml power_lines (via analysis/out/ch10_trips.json). Schematic."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
AN = VOL / "analysis" / "out"
FIG = VOL / "figures" / "out"
FIG.mkdir(parents=True, exist_ok=True)
_FONTS = VOL.parents[1] / "design" / "docs" / "assets" / "fonts"
for _f in sorted(_FONTS.glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
plt.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9.5, "axes.titlesize": 10.5, "axes.labelsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#e3e3e3", "grid.linewidth": 0.6, "figure.facecolor": "white",
    "axes.facecolor": "white", "legend.frameon": False, "savefig.facecolor": "white"})
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]


def save(fig, name):
    fig.savefig(FIG / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", FIG / f"{name}.png")

from matplotlib.patches import FancyBboxPatch
d = json.loads((AN / "ch10_trips.json").read_text())
fig, ax = plt.subplots(figsize=(7.6, 4.8)); ax.set_axis_off(); ax.set_xlim(0, 100); ax.set_ylim(0, 62)
def box(x, y, w, h, t, fc="#e8eef5", ec=C[0], fs=7.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3", fc=fc, ec=ec, lw=0.9))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)
box(1, 50, 15, 6, "Wing strings\n4 \u00d7 18 cells")
box(1, 41, 15, 6, "\u00b1X face strings\n2 \u00d7 18 cells")
box(1, 32, 15, 6, "\u00b1Y, +Z strings\n9, 9, 5 cells")
box(21, 50, 11, 6, "4 buck\nMPPT"); box(21, 41, 11, 6, "2 buck\nMPPT"); box(21, 32, 11, 6, "3 boost\nMPPT")
for y in (53, 44, 35):
    ax.annotate("", (21, y), (16.6, y), arrowprops=dict(arrowstyle="->", lw=0.8))
ax.plot([40, 40], [4, 58], color="k", lw=2.2); ax.text(40, 59.5, "28.8 V battery-clamped bus\n(24.0\u201333.4 V)", ha="center", fontsize=7.5)
for y in (53, 44, 35):
    ax.plot([32.6, 40], [y, y], color="k", lw=0.9)
box(0.5, 14, 13.5, 9, "BPX battery\n8S-1P, 100 Wh\nno internal OC\nprotection", fc="#fdf0e6", ec=C[1], fs=6.8)
box(16, 15.5, 9, 6, "fuse\n(proposed)", fc="#ffffff", ec=C[1], fs=6.8)
box(28, 15.5, 9, 6, "main-bus\nlimiter\n(proposed)", fc="#ffffff", ec=C[1], fs=6.5)
ax.plot([14.3, 15.7], [18.5, 18.5], color="k", lw=0.9); ax.plot([25.3, 27.7], [18.5, 18.5], color="k", lw=0.9)
ax.plot([37.3, 40], [18.5, 18.5], color="k", lw=0.9)
rows = d["rows"]
for k, r in enumerate(rows):
    y = 56 - k * 6
    sw = "LCL" if r["line"] not in ("obc", "ttc_rx") else "LCL, unswitched"
    ax.plot([40, 50], [y, y], color="k", lw=0.9)
    box(50, y - 2.2, 14, 4.4, sw, fc="#ffffff", fs=6.8)
    ax.plot([64.6, 70], [y, y], color="k", lw=0.9)
    col = C[1] if r["ratio_trip_to_imax"] > 4 or r["ratio_trip_to_imax"] < 1.4 else C[0]
    ax.text(71, y, f"{k} {r['line']}: {r['p_max_W']:.1f} W max, trip {r['trip_A']:.2f} A ({r['ratio_trip_to_imax']:.1f}\u00d7)",
            va="center", fontsize=7, color=col)
ax.text(50, 0.5, "Ratio = trip current / worst-case current at 24.0 V; orange: above 4\u00d7 or below 1.4\u00d7 (section 10.2.3).", fontsize=7, color=C[6])
save(fig, "fig_s3_10_1_pdm")
