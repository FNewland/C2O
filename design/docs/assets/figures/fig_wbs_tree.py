"""Standard CubeSat work breakdown structure (Chapter 16 §16.2.1): Mission Total
branching to the ten Level-1 elements with their typical share of total cost,
and 5.0 Spacecraft Bus Hardware expanded to 5.1–5.8."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
from oer_style import apply_style, COLORS, save

apply_style()
# Indented WBS tree on an inch grid at about the print width (5.3 in -> 4.42 in), so the
# 8.5-9 pt text prints at >= 7 pt. Each Level-1 element carries a bar for its cost share.
W_FIG, H_FIG = 5.3, 5.45
fig = plt.figure(figsize=(W_FIG, H_FIG))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W_FIG)
ax.set_ylim(0, H_FIG)
ax.set_axis_off()
ax.grid(False)

groups = {
    "mgmt": ("Management (1–3)", COLORS["accent_5"]),
    "space": ("Space segment (4–6)", COLORS["accent"]),
    "sw": ("Software (7)", COLORS["accent_4"]),
    "launch": ("Launch (8)", COLORS["accent_2"]),
    "ground": ("Ground and operations (9–10)", COLORS["accent_3"]),
}
level1 = [
    ("1.0", "Programme Management", 5, "mgmt"),
    ("2.0", "Systems Engineering", 5, "mgmt"),
    ("3.0", "Mission Assurance", 3, "mgmt"),
    ("4.0", "Payload", 20, "space"),
    ("5.0", "Spacecraft Bus Hardware", 27, "space"),
    ("6.0", "Integration and Test", 12, "space"),
    ("7.0", "Software (flight + ground)", 8, "sw"),
    ("8.0", "Launch Services", 10, "launch"),
    ("9.0", "Ground Segment", 5, "ground"),
    ("10.0", "Operations", 5, "ground"),
]
level2 = [
    ("5.1", "Structure and mechanisms"), ("5.2", "EPS (array, battery, board)"),
    ("5.3", "AOCS (sensors + actuators)"), ("5.4", "TT&C (radio + antenna)"),
    ("5.5", "OBC and data handling"), ("5.6", "Thermal control"),
    ("5.7", "Propulsion (if applicable)"), ("5.8", "Harness and cabling"),
]



INK = COLORS["ink"]
RB = dict(boxstyle="round,pad=0.0,rounding_size=0.04")

# root
top = H_FIG - 0.02
ax.add_patch(FancyBboxPatch((0.02, top - 0.3), 2.0, 0.3, **RB, facecolor=INK, edgecolor=INK, zorder=3))
ax.text(0.12, top - 0.15, "Mission Total", ha="left", va="center", fontsize=9.5, fontweight="bold",
        color="#ffffff", zorder=4)
ax.text(1.92, top - 0.15, "100 %", ha="right", va="center", fontsize=9, color="#ffffff", zorder=4)

X_TRUNK, X_BOX, BOX_W, BOX_H = 0.2, 0.36, 2.5, 0.23
X_BAR, IN_PER_PCT = X_BOX + BOX_W + 0.1, 0.062
P1, P2 = 0.285, 0.198                      # Level-1 and Level-2 row pitch
y = top - 0.3 - 0.06 - P1 / 2
ys = []
for num, name, pct, g in level1:
    col = groups[g][1]
    ys.append(y)
    ax.plot([X_TRUNK, X_BOX], [y, y], color=INK, lw=1.0, zorder=2)
    ax.add_patch(FancyBboxPatch((X_BOX, y - BOX_H / 2), BOX_W, BOX_H, **RB, facecolor=col,
                                edgecolor=col, zorder=3))
    ax.text(X_BOX + 0.07, y, num, ha="left", va="center", fontsize=8.5, fontweight="bold",
            color="#ffffff", zorder=4)
    ax.text(X_BOX + 0.42, y, name, ha="left", va="center", fontsize=8.5, fontweight="bold",
            color="#ffffff", zorder=4)
    ax.add_patch(FancyBboxPatch((X_BAR, y - BOX_H / 2 + 0.04), pct * IN_PER_PCT, BOX_H - 0.08,
                                boxstyle="square,pad=0", facecolor=col, edgecolor="none",
                                alpha=0.45, zorder=3))
    ax.text(X_BAR + pct * IN_PER_PCT + 0.06, y, f"{pct} %", ha="left", va="center", fontsize=8.5,
            fontweight="bold", color=INK, zorder=4)
    y -= P1
    if num == "5.0":                       # Level 2 of 5.0, indented under it
        y5 = ys[-1]
        x2 = X_BOX + 0.2
        y = y5 - BOX_H / 2 - 0.02
        y2s = []
        for n2, name2 in level2:
            y -= P2 / 2 if not y2s else P2
            y2s.append(y)
            ax.plot([x2, x2 + 0.14], [y, y], color=COLORS["accent"], lw=0.9, zorder=2)
            ax.text(x2 + 0.2, y, f"{n2}   {name2}", ha="left", va="center", fontsize=8.5,
                    color=INK, zorder=4)
        ax.plot([x2, x2], [y5 - BOX_H / 2, y2s[-1]], color=COLORS["accent"], lw=0.9, zorder=2)
        y -= P2 / 2 + 0.04 + P1 / 2
ax.plot([X_TRUNK, X_TRUNK], [top - 0.3, ys[-1]], color=INK, lw=1.0, zorder=2)
ax.text(X_BAR, top - 0.15, "share of total cost", ha="left", va="center", fontsize=8.5,
        style="italic", color=COLORS["grey"])

# legend and note
handles = [Patch(color=c, label=l) for l, c in groups.values()]
yl = ys[-1] - P1 / 2 - 0.05
ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.0, yl / H_FIG), ncol=2, fontsize=8.5,
          handlelength=1.2, columnspacing=1.0, frameon=False, borderaxespad=0, borderpad=0,
          labelspacing=0.35)
ax.text(0.02, yl - 0.62, "Percentages are a typical starting allocation for a university or\n"
        "small-company CubeSat; 4.0, 6.0 and 7.0 also have Level-2 elements (not shown).",
        ha="left", va="top", fontsize=8.5, style="italic", color=COLORS["grey"])

save(fig, Path(__file__).stem, pad=0.05)
