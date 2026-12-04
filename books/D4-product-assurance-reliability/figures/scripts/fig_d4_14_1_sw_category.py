#!/usr/bin/env python3
"""Figure 14.1: software criticality category from the function category and the compensating
provisions (redrawn as a matrix from the logic of ECSS-Q-ST-80C Rev.2 Annex D, Table D-1),
with EOSAT-1 software items placed in their cells (this book's assignment, Chapter 14)."""
from _d4style import plt, COLORS, save
from matplotlib.patches import Rectangle

fig, ax = plt.subplots(figsize=(8.0, 4.6))
rows = ["I\n(catastrophic)", "II\n(critical)", "III\n(major)", "IV\n(minor)"]
cols = ["no compensating\nprovision", "compensated by hardware,\nprocedure or higher-category SW", "software that is itself\nthe compensating provision"]
grid = [["A", "B", "A"], ["B", "C", "B"], ["C", "D", "C"], ["D", "D", "D"]]
shade = {"A": COLORS["accent_2"], "B": COLORS["accent"], "C": COLORS["accent_6"], "D": COLORS["grey_light"]}
for i in range(4):
    for j in range(3):
        c = grid[i][j]
        ax.add_patch(Rectangle((j, 3 - i), 1, 1, facecolor=shade[c], alpha=0.35 if c != "D" else 0.6, edgecolor="white", lw=2))
        ax.text(j + 0.08, 3 - i + 0.78, c, fontsize=15, weight="bold", color=COLORS["ink"])
items = {(1, 0): "FDIR rule table\nS12/S19 tables\nsafe-mode logic", (1, 2): "OBCP 2 safe-mode entry\nS19 propulsion aborts",
         (1, 1): "OBCP 4 orbit manoeuvre\n(aborts in S19)", (2, 0): "payload processing\nOBCP 1, OBCP 3", (3, 0): "ground tools"}
for (i, j), t in items.items():
    ax.text(j + 0.5, 3 - i + 0.38, t, ha="center", va="center", fontsize=7.5)
ax.set_xlim(0, 3); ax.set_ylim(0, 4)
ax.set_xticks([0.5, 1.5, 2.5]); ax.set_xticklabels(cols, fontsize=8)
ax.set_yticks([3.5, 2.5, 1.5, 0.5]); ax.set_yticklabels(rows, fontsize=8)
ax.set_ylabel("Category of the function the software serves")
ax.tick_params(length=0); ax.grid(False)
for s in ax.spines.values(): s.set_visible(False)
save(fig, "fig_d4_14_1_sw_category")
