"""Technology readiness level ladder with the evidence environment for each band."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from oer_style import apply_style, COLORS, save

apply_style()
# Inch grid at about the print width (5.3 in -> 4.42 in): 8.5-9 pt text prints at >= 7 pt.
W_FIG, H_FIG = 5.3, 4.2
fig = plt.figure(figsize=(W_FIG, H_FIG))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W_FIG)
ax.set_ylim(0, H_FIG)
ax.axis("off")
ax.text(W_FIG / 2, H_FIG - 0.02, "Technology readiness level (TRL) ladder", ha="center", va="top",
        fontsize=10, fontweight="semibold")

trls = [
    (1, "Basic principles observed",               COLORS["grey"]),
    (2, "Technology concept formulated",           COLORS["grey"]),
    (3, "Analytical / experimental proof\nof concept", COLORS["grey"]),
    (4, "Component validation in laboratory",      COLORS["accent_3"]),
    (5, "Component validation in\nrelevant environment", COLORS["accent_3"]),
    (6, "System/subsystem demo in\nrelevant environment", COLORS["accent_3"]),
    (7, "System prototype demo in space",          COLORS["accent"]),
    (8, "System qualified through test and demo",  COLORS["accent"]),
    (9, "Flight-proven in successful mission",     COLORS["accent_2"]),
]
BW, BH, PITCH, Y0 = 3.45, 0.38, 0.42, 0.02
row_y = [Y0 + k * PITCH for k in range(9)]          # bottom of each bar
for idx, (trl, label, color) in enumerate(trls):
    y = row_y[idx]
    ax.add_patch(FancyBboxPatch((0.02, y + 0.02), BW - 0.04, BH - 0.04, boxstyle="round,pad=0.02",
                                linewidth=0, facecolor=color, alpha=0.85))
    ax.text(0.1, y + BH / 2, f"TRL {trl}", color="white", fontsize=9, fontweight="bold", va="center")
    ax.text(0.68, y + BH / 2, label, color="white", fontsize=8.5, va="center", linespacing=1.05)

XN = BW + 0.13
notes = [   # (key, text, top of the note block)
    ("TRL 1–3", "Research and internal\nR&D — not selectable\nfor flight", row_y[2] + BH),
    ("TRL 4–6", "Ground evidence;\nCubeSat buses usually\nbuy COTS at TRL ≥ 6", row_y[3] + 0.84),
    ("TRL 7",   "First in-orbit demo —\nthe costliest gap\n(6 → 7)", row_y[6] + BH),
    ("TRL 8–9", "Operational missions —\nflight heritage\ndrives selection", row_y[8] + BH),
]
for k, v, top in notes:
    ax.text(XN, top, k, fontsize=9, fontweight="bold", color=COLORS["ink"], va="top")
    ax.text(XN, top - 0.19, v, fontsize=8.5, color=COLORS["ink"], va="top", linespacing=1.15)

save(fig, Path(__file__).stem, pad=0.05)
