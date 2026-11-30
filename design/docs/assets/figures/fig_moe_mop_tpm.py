"""Need → MoE → objective → MoP → requirement → TPM chain (Ch 4 §4.3.3).

Vertical flow with the agricultural-monitoring examples of Table 4.3.3 beside
each level, and the owner / lifecycle phase at which each measure is evaluated.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from oer_style import apply_style, COLORS, save

apply_style()

levels = [
    ("Stakeholder need", "operational problem stated by the users",
     "“Timely crop assessments\nfor food security”",
     "", COLORS["ink"]),
    ("MoE · Measure of Effectiveness", "how well the system satisfies the need",
     "“% of crop assessments\ndelivered within 5 days\nof acquisition”",
     "users / stakeholders —\nevaluated in Phase E", COLORS["accent"]),
    ("Mission objective", "specific, measurable goal",
     "“Provide 10 m GSD\nmultispectral imagery,\nrevisit ≤ 5 days,\ndata latency ≤ 24 h”",
     "", COLORS["ink"]),
    ("MoP · Measure of Performance", "technical performance of the system",
     "“GSD ≤ 10 m at nadir”",
     "systems engineer —\nverified in Phase C/D", COLORS["accent_2"]),
    ("Technical requirement", "verifiable “shall” statement",
     "“The payload shall achieve\nGSD ≤ 10 m at nadir from\nthe operational orbit”",
     "", COLORS["ink"]),
    ("TPM · Technical Performance Measure", "design parameter tracked over time",
     "“Current best estimate of\nimager mass versus the\n1.5 kg allocation”",
     "design team — tracked\nin every phase", COLORS["accent_3"]),
]

# Inch grid at about the print width (5.3 in -> 4.42 in): 8.5-9 pt text prints at >= 7 pt.
W_FIG, H_FIG = 5.3, 6.4
fig = plt.figure(figsize=(W_FIG, H_FIG))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W_FIG)
ax.set_ylim(0, H_FIG)
ax.axis("off")

bw, bh, x0 = 2.8, 0.62, 0.03
xe = x0 + bw + 0.17          # example column
pitch = 0.99
top0 = H_FIG - 0.5
for i, (title, sub, example, owner, col) in enumerate(levels):
    y = top0 - bh - i * pitch
    filled = col != COLORS["ink"]
    ax.add_patch(FancyBboxPatch((x0, y), bw, bh, boxstyle="round,pad=0.025",
                                facecolor=col if filled else "white",
                                edgecolor=col, linewidth=1.3))
    tc = "white" if filled else COLORS["ink"]
    ax.text(x0 + bw / 2, y + bh * 0.68, title, ha="center", va="center",
            fontsize=8.5, fontweight="bold", color=tc)
    ax.text(x0 + bw / 2, y + bh * 0.28, sub, ha="center", va="center",
            fontsize=8.5, color=tc, style="italic")
    # example and owner on the right
    ex = ax.text(xe, y + bh, example, ha="left",
                 va="top", fontsize=8.5, color=COLORS["ink"], linespacing=1.15)
    if owner:
        # owner line placed directly under the (variable-height) example text
        fig.canvas.draw()
        bb = ex.get_window_extent().transformed(ax.transData.inverted())
        ax.text(xe, bb.y0 - 0.05, owner, ha="left", va="top",
                fontsize=8.5, color=col, style="italic", linespacing=1.1)
    if i < len(levels) - 1:
        ax.add_patch(FancyArrowPatch((x0 + bw / 2, y - 0.03), (x0 + bw / 2, y - pitch + bh + 0.03),
                                     arrowstyle="-|>", mutation_scale=10,
                                     color=COLORS["grey"], linewidth=1.3))
# column headings
ax.text(x0 + bw / 2, H_FIG - 0.03, "Level", ha="center", va="top", fontsize=9.5, fontweight="bold",
        color=COLORS["grey"])
ax.text(xe, H_FIG - 0.03, "Example (agricultural monitoring)\nowner · when evaluated",
        ha="left", va="top", fontsize=9.5, fontweight="bold", color=COLORS["grey"], linespacing=1.15)
save(fig, Path(__file__).stem, pad=0.05)
