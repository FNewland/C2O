"""NASA / ECSS lifecycle phases & review gates (gates placed per NPR 7120.5 and ECSS-M-ST-10C)."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from oer_style import apply_style, COLORS, save

apply_style()

phases = [
    ("Pre-Phase A / 0", "Concept\nStudies",                COLORS["accent"]),
    ("Phase A",     "Concept &\nTech Dev",             COLORS["accent"]),
    ("Phase B",     "Preliminary\nDesign",             COLORS["accent_3"]),
    ("Phase C",     "Final\nDesign",                   COLORS["accent_3"]),
    ("Phase D",     "Assembly,\nIntegration\n& Test",  COLORS["accent_5"]),
    ("Phase E",     "Operations &\nSustainment",       COLORS["accent_2"]),
    ("Phase F",     "Closeout",                        COLORS["grey"]),
]
gates_nasa = ["MCR", "SRR", "SDR", "PDR", "CDR", "SIR", "ORR", "FRR", "DR"]
gates_ecss = ["MDR", "PRR", "SRR", "PDR", "CDR", "QR", "AR", "FRR", "ELR"]

# Vertical layout (time runs downwards), data units = inches, sized for the 4.42 in
# print column: phase names 9 pt, everything else 8.5 pt.  The phase axis keeps the
# original units (phase widths below; 12.7 units in all), scaled by S in/unit.
W, S, TOP = 5.3, 0.37, 0.72
H = TOP + 12.7 * S + 0.06
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")


def yv(u):                     # phase-axis position (units) → y (in)
    return H - TOP - u * S


XB0, XB1 = 1.32, 3.98          # phase column
u = 0.0
for i, (code, label, color) in enumerate(phases):
    w = [1.7, 1.7, 1.8, 1.8, 1.9, 2.4, 1.4][i]
    ax.add_patch(FancyBboxPatch((XB0, yv(u + w) + 0.012), XB1 - XB0, w * S - 0.024,
                                boxstyle="round,pad=0.0,rounding_size=0.04",
                                linewidth=0, facecolor=color, alpha=0.9))
    ym = yv(u + w / 2)
    nl = label.count("\n") + 1
    ax.text((XB0 + XB1) / 2, ym + 0.075, label, ha="center", va="center",
            fontsize=9, color="white", fontweight="bold", linespacing=1.0)
    ax.text((XB0 + XB1) / 2, ym + 0.075 - 0.075 * (nl + 1) - 0.02, code, ha="center", va="center",
            fontsize=8.5, color="white", style="italic")
    u += w

# Phase boundaries (units down the phase axis): Pre-A|A 1.7, A|B 3.4, B|C 5.2, C|D 7.0, D|E 8.9, E|F 11.3, end F 12.7.
# NASA (NPR 7120.5): MCR ends Pre-A; SRR inside A; SDR ends A; PDR ends B; CDR late in C;
# SIR ends C; ORR and FRR inside D (launch at D|E); DR ends E.
xpos_nasa = [1.7, 2.55, 3.4, 5.2, 6.45, 7.0, 8.0, 8.55, 11.3]
# ECSS (ECSS-M-ST-10C): MDR ends 0; PRR ends A; SRR early in B; PDR ends B; CDR ends C;
# QR inside D; AR ends D; FRR and ELR (end of LEOP) early in E.
xpos_ecss = [1.7, 3.4, 3.95, 5.2, 7.0, 7.95, 8.9, 9.4, 9.95]
ax.text(1.17, H - TOP + 0.08, "NASA reviews", fontsize=9, color=COLORS["ink"], fontweight="bold",
        va="bottom", ha="right")
for pu, label in zip(xpos_nasa, gates_nasa):
    ax.plot([1.2], [yv(pu)], ">", color=COLORS["accent_2"], ms=7)
    ax.text(1.06, yv(pu), label, ha="right", va="center", fontsize=8.5,
            color=COLORS["accent_2"], fontweight="bold")

ax.text(4.13, H - TOP + 0.08, "ECSS reviews", fontsize=9, color=COLORS["ink"], fontweight="bold",
        va="bottom", ha="left")
for pu, label in zip(xpos_ecss, gates_ecss):
    ax.plot([4.1], [yv(pu)], "<", color=COLORS["accent_3"], ms=7)
    ax.text(4.24, yv(pu), label, ha="left", va="center", fontsize=8.5,
            color=COLORS["accent_3"], fontweight="bold")

ax.text(W / 2, H - 0.04, "Project lifecycle phases and review gates — NASA vs ECSS",
        ha="center", va="top", fontsize=11, fontweight="semibold")
save(fig, Path(__file__).stem, pad=0.05)
