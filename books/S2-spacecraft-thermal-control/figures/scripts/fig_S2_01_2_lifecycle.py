#!/usr/bin/env python3
"""Figure 1.2: thermal activities against ECSS phases and reviews (schematic Gantt).

Phases and reviews per ECSS-M-ST-10C as summarised in ECSS-E-ST-10-02C; the activity bars are the
book's planning convention for a protoflight CubeSat (Chapter 1, section 1.3). No data file.
Output: figures/out/fig_S2_01_2_lifecycle.png (200 dpi). CC BY 4.0.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS, SERIES  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

apply_style()
phases = [("0", 0, 1), ("A", 1, 2.5), ("B", 2.5, 4.5), ("C", 4.5, 6.5), ("D", 6.5, 9), ("E", 9, 12), ("F", 12, 13)]
reviews = [("MDR", 1), ("PRR", 2.5), ("SRR", 3.2), ("PDR", 4.5), ("CDR", 6.5), ("QR", 8.3), ("AR", 8.7),
           ("FRR", 9.0), ("ELR", 12.9)]
acts = [("Environment definition and cases", 0.6, 4.5, 0), ("Single-node and budget estimates", 1.0, 3.6, 0),
        ("Requirements, AFTs, margin policy", 1.8, 4.6, 1), ("Detailed network model (TMM/GMM)", 3.4, 7.0, 2),
        ("Design: coatings, heaters, radiators", 3.0, 6.6, 2), ("Unit-level thermal tests", 5.8, 7.6, 3),
        ("Thermal balance + TVAC (system)", 7.4, 8.5, 3), ("Test-model correlation", 7.9, 8.9, 3),
        ("Flight predictions, limits, hand-over", 8.4, 9.5, 4), ("In-orbit correlation and trending", 9.0, 12.4, 4),
        ("Passivation thermal state", 12.0, 12.9, 4)]
fig, ax = plt.subplots(figsize=(10, 4.6))
for k, (p, a, b) in enumerate(phases):
    ax.axvspan(a, b, color=COLORS["band"] if k % 2 == 0 else "white", zorder=0)
    ax.text((a + b) / 2, len(acts) + 0.6, p if b - a < 1.2 else f"Phase {p}", ha="center", fontsize=9, weight="bold")
for name, x in reviews:
    ax.plot([x, x], [-0.6, len(acts) + 0.3], color=COLORS["grey"], lw=0.8, ls="--", zorder=1)
    ax.text(x, -0.8, name, ha="center", fontsize=7, rotation=90, va="top")
for i, (lab, a, b, c) in enumerate(acts):
    y = len(acts) - 1 - i
    ax.barh(y, b - a, left=a, height=0.6, color=SERIES[c], zorder=2)
    ax.text(a - 0.08, y, lab, ha="right", va="center", fontsize=8, zorder=3,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
ax.set_xlim(-4.2, 13.2)
ax.set_ylim(-2.6, len(acts) + 1.2)
ax.axis("off")
ax.set_title("Thermal work across the ECSS project phases (schematic; time not to scale)", fontsize=10)
out = VOL / "figures" / "out" / "fig_S2_01_2_lifecycle.png"
fig.savefig(out, dpi=200, bbox_inches="tight")
print(out)
