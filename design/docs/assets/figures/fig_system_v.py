"""System-V model: decomposition (left) and integration & verification (right)."""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from oer_style import apply_style, COLORS, save

apply_style()
# Inch grid at about the print width (5.3 in -> 4.42 in): 8.5-9 pt text prints at >= 7 pt.
W_FIG, H_FIG = 5.3, 3.92
fig = plt.figure(figsize=(W_FIG, H_FIG))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W_FIG)
ax.set_ylim(0, H_FIG)
ax.axis("off")
CX = W_FIG / 2
ax.text(CX, H_FIG - 0.02, "System-V model", ha="center", va="top", fontsize=10,
        fontweight="semibold")

left_levels = [("Mission needs", COLORS["accent"]), ("System requirements", COLORS["accent"]),
               ("Subsystem specs", COLORS["accent_6"]), ("Component specs", COLORS["accent_6"])]
right_levels = [("Mission acceptance", COLORS["accent_2"]), ("System V&V", COLORS["accent_2"]),
                ("Subsystem test", COLORS["accent_3"]), ("Component test", COLORS["accent_3"])]

W, H = 1.76, 0.36
ys = [3.0, 2.48, 1.96, 1.44]
xs_left = 0.33 + W / 2 + np.array([0, 0.15, 0.30, 0.45])
xs_right = W_FIG - xs_left
apex = (CX, 0.42)

ax.plot([xs_left[0], apex[0]], [ys[0], apex[1]], color=COLORS["grey"], alpha=0.5, lw=1.2, zorder=0)
ax.plot([xs_right[0], apex[0]], [ys[0], apex[1]], color=COLORS["grey"], alpha=0.5, lw=1.2, zorder=0)
for xl, xr, y in zip(xs_left, xs_right, ys):
    ax.plot([xl + W / 2, xr - W / 2], [y, y], "--", color=COLORS["grey"], alpha=0.7, lw=0.9, zorder=0)
ax.text(CX, H_FIG - 0.27, "traceability: each requirement ↔ the activity that verifies it",
        ha="center", va="top", fontsize=8.5, color=COLORS["grey"], style="italic")


def label_box(x, y, txt, color):
    ax.add_patch(FancyBboxPatch((x - W / 2 + 0.02, y - H / 2 + 0.02), W - 0.04, H - 0.04,
                                boxstyle="round,pad=0.02", linewidth=0, facecolor=color, alpha=0.95))
    ax.text(x, y, txt, ha="center", va="center", fontsize=8.5, color="white", fontweight="bold")


for (lbl, color), x, y in zip(left_levels, xs_left, ys):
    label_box(x, y, lbl, color)
for (lbl, color), x, y in zip(right_levels, xs_right, ys):
    label_box(x, y, lbl, color)

ax.add_patch(FancyBboxPatch((apex[0] - 1.3, apex[1] - 0.27), 2.6, 0.54, boxstyle="round,pad=0.02",
                            linewidth=0, facecolor=COLORS["ink"], alpha=1.0, zorder=2))
ax.text(apex[0], apex[1] + 0.1, "Implementation", ha="center", va="center",
        fontsize=9, color="white", fontweight="bold", zorder=3)
ax.text(apex[0], apex[1] - 0.11, "(build · inspect · unit test)", ha="center", va="center",
        fontsize=8.5, color="white", style="italic", zorder=3)

ax.text(0.33, ys[0] + 0.36, "DECOMPOSITION", fontsize=9.5, color=COLORS["accent"], fontweight="bold",
        va="center")
ax.text(W_FIG - 0.33, ys[0] + 0.36, "INTEGRATION & VERIFICATION", fontsize=9.5, color=COLORS["accent_2"],
        fontweight="bold", ha="right", va="center")

ax.annotate("", xy=(0.2, ys[3] - 0.1), xytext=(0.2, ys[0] - 0.25),
            arrowprops=dict(arrowstyle="->", color=COLORS["accent"], lw=1.2))
ax.text(0.07, (ys[0] + ys[3]) / 2 - 0.1, "decompose", rotation=90, fontsize=9, color=COLORS["accent"],
        ha="center", va="center", fontweight="bold")
ax.annotate("", xy=(W_FIG - 0.2, ys[0] - 0.25), xytext=(W_FIG - 0.2, ys[3] - 0.1),
            arrowprops=dict(arrowstyle="->", color=COLORS["accent_2"], lw=1.2))
ax.text(W_FIG - 0.07, (ys[0] + ys[3]) / 2 - 0.1, "integrate", rotation=90, fontsize=9,
        color=COLORS["accent_2"], ha="center", va="center", fontweight="bold")

save(fig, Path(__file__).stem, pad=0.05)
