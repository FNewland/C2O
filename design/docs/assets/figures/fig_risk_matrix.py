"""5x5 risk matrix (L × C scheme of Ch 15 §15.2.3) with the CubeSat risks of Ch 15 §15.2.4.

Bands follow §15.2.3: Low 1–4, Medium 5–9, High 10–15, Critical 16–25.
Risks R1–R9 are the rows of the §15.2.4 table, plotted at (consequence, likelihood).
"""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from oer_style import apply_style, COLORS, save

apply_style()
fig, ax = plt.subplots(figsize=(5.0, 7.3))

BANDS = [(4, "#a9cc85", COLORS["ink"]),      # Low
         (9, "#e6d27a", COLORS["ink"]),      # Medium
         (15, "#d97a45", "white"),           # High
         (25, "#b03a2e", "white")]           # Critical


def band(score):
    for top, fc, tc in BANDS:
        if score <= top:
            return fc, tc


for c in range(1, 6):
    for l in range(1, 6):
        score = c * l
        fc, tc = band(score)
        ax.add_patch(Rectangle((c - 1, l - 1), 1, 1, facecolor=fc, edgecolor="white", lw=1.5))
        ax.text(c - 0.5, l - 0.62, f"{score}", ha="center", va="center",
                color=tc, fontsize=11, fontweight="bold")

# (id, name, L, C) — §15.2.4 table
risks = [
    ("R1", "Deployment mechanism failure", 3, 4),
    ("R2", "Communication loss after separation", 2, 5),
    ("R3", "ADCS misses pointing specification", 3, 3),
    ("R4", "Power budget negative in eclipse", 2, 4),
    ("R5", "COTS radiation failure (SEU/SEL)", 2, 4),
    ("R6", "Software bug → spurious safe mode", 4, 2),
    ("R7", "Thermal exceedance (hot case)", 2, 3),
    ("R8", "Launch delay", 3, 2),
    ("R9", "Spectrum licensing delay", 3, 2),
]
cells = {}
for rid, _, L, C in risks:
    cells.setdefault((C, L), []).append(rid)
for (C, L), ids in cells.items():
    n = len(ids)
    for k, rid in enumerate(ids):
        bx = C - 0.5 + (k - (n - 1) / 2) * 0.42
        by = L - 0.25
        ax.add_patch(plt.Circle((bx, by), 0.19, color=COLORS["ink"], zorder=3))
        ax.text(bx, by, rid, ha="center", va="center", color="white", fontsize=8.5,
                fontweight="bold", zorder=4)

ax.set_xlim(-0.05, 5.05)
ax.set_ylim(-0.05, 5.05)
ax.set_aspect("equal")
ax.set_xticks(np.arange(0.5, 5.5))
ax.set_xticklabels(["1\nNegligible", "2\nMinor", "3\nModerate", "4\nMajor", "5\nCatastrophic"], fontsize=9)
ax.set_yticks(np.arange(0.5, 5.5))
ax.set_yticklabels(["1\nVery low", "2\nLow", "3\nMedium", "4\nHigh", "5\nVery high"], fontsize=9)
ax.tick_params(length=0)
ax.set_xlabel("Consequence (severity)", fontsize=9.5)
ax.set_ylabel("Likelihood", fontsize=9.5)
ax.set_title("5×5 risk matrix (this book's scheme)\nwith the risks of §15.2.4", fontsize=10)
ax.grid(False)
for spine in ax.spines.values():
    spine.set_visible(False)

# band key and risk key under the axes
from matplotlib.patches import Patch
handles = [Patch(facecolor=fc, label=lab) for (top, fc, _), lab in
           zip(BANDS, ["Low 1–4", "Medium 5–9", "High 10–15", "Critical 16–25"])]
ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.19), ncol=4,
          fontsize=9, handlelength=1.0, columnspacing=0.8, handletextpad=0.3)
# risk key: one column (keeps the figure narrow)
key = "\n".join(f"{rid}  {name}" for rid, name, _, _ in risks)
ax.text(-0.3, -1.75, key, ha="left", va="top", fontsize=8.5, color=COLORS["ink"],
        linespacing=1.3, transform=ax.transData, clip_on=False)

save(fig, Path(__file__).stem, pad=0.05)
