#!/usr/bin/env python3
"""Fig. 6.1 -- schematic cross-section of a Li-ion cell during discharge (not to scale)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8.5, "figure.facecolor": "white"})
fig, ax = plt.subplots(figsize=(8.0, 3.8))
ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
layers = [(0.6, 0.25, "#b87333", "Cu current\ncollector"), (0.85, 2.3, "#555555", "graphite anode\n(Li$_x$C$_6$)"),
          (3.15, 0.35, "#dddddd", "separator"), (3.5, 0.25, "#ffffff", ""), (3.5, 2.3, "#1f4e79", "NMC cathode\n(Li$_{1-x}$MO$_2$)"),
          (5.8, 0.25, "#a0a0a0", "Al current\ncollector")]
y0, h = 1.0, 3.0
for x, w, col, lab in layers:
    if not lab:
        continue
    ax.add_patch(Rectangle((x, y0), w, h, fc=col, ec="#1f1f1f", lw=0.8, alpha=0.85 if col not in ("#dddddd",) else 1))
    ax.text(x + w / 2, y0 - 0.35, lab, ha="center", va="top", fontsize=7.8)
ax.add_patch(Rectangle((0.85, y0), 5.0, h, fc="none", ec="#1f1f1f", lw=0.4, ls=":"))
for k in range(6):
    yy = 1.4 + 0.42 * k
    ax.annotate("", xy=(4.3, yy), xytext=(2.0, yy), arrowprops=dict(arrowstyle="->", color="#c55a11", lw=1.0))
    ax.add_patch(Circle((2.0, yy), 0.07, color="#c55a11"))
ax.text(3.15, 4.25, "Li$^+$ through electrolyte", ha="center", color="#c55a11", fontsize=8)
ax.annotate("", xy=(5.9, 4.7), xytext=(0.7, 4.7), arrowprops=dict(arrowstyle="->", color="#1f1f1f", lw=1.0))
ax.text(3.3, 4.8, "e$^-$ through the external load", ha="center", fontsize=8)
ax.plot([0.7, 0.7], [4.0, 4.7], color="#1f1f1f", lw=1.0); ax.plot([5.9, 5.9], [4.0, 4.7], color="#1f1f1f", lw=1.0)
txt = ("Discharge: Li leaves graphite, enters the cathode.\n"
       "Charge reverses both flows.\n\n"
       "SEI film on graphite: grows with time,\n temperature and high state of charge\n (calendar fade).\n\n"
       "Lithium plating on graphite: charging\n cold or fast (Section 6.3.3).\n\n"
       "18650 can: CID and vent in the cap\n(GS-cell datasheet).")
ax.text(6.6, 4.4, txt, va="top", fontsize=7.8)
fig.savefig(VOL / "figures/out/fig_s3_06_1_cell.png", dpi=200, bbox_inches="tight")
