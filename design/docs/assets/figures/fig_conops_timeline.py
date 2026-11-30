"""ConOps timeline — LEOP → Commissioning → Nominal → Extended → Disposal (Ch 4 §4.8.2).

Durations and activities follow the Ch 4 mission-phase table (typical CubeSat).
Drawn as a vertical list so that the activity notes stay legible in print.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from oer_style import apply_style, COLORS, save

apply_style()
# Vertical timeline (time runs downwards), data units = inches, sized for the
# 4.42 in print column: phase names 9.5 pt, everything else 8.5 pt.
phases = [
    ("LEOP",               COLORS["accent_2"], "1–3 days",
     "Separation, antenna deploy,\nfirst contact, detumble,\ninitial health check"),
    ("Commissioning",      COLORS["accent_3"], "2–4 weeks",
     "Subsystem checkout,\npayload calibration, first light,\norbit determination"),
    ("Nominal operations", COLORS["accent"], "Months to years",
     "Pass planning, imaging, downlink,\nmomentum management,\nanomaly response"),
    ("Extended ops",       COLORS["accent_4"], "Beyond design life",
     "Continued operations\nwith degraded performance"),
    ("Disposal",           COLORS["grey"], "Days to months",
     "Passivation; de-orbit\nmanoeuvre or natural decay\n(≤ 25-yr decay clock)"),
]
W, ROW, BOXH, TOP = 5.3, 0.66, 0.56, 0.42
H = TOP + ROW * len(phases) + 0.04
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")
ax.text(W / 2, H - 0.04, "Mission operations timeline (representative LEO mission)",
        ha="center", va="top", fontsize=11, fontweight="semibold")

XB, BW, XT = 0.36, 1.85, 2.34
for k, (name, color, dur, txt) in enumerate(phases):
    yc = H - TOP - ROW * k - ROW / 2
    box = FancyBboxPatch((XB, yc - BOXH / 2), BW, BOXH, boxstyle="round,pad=0.02",
                         linewidth=0, facecolor=color, alpha=0.92)
    ax.add_patch(box)
    ax.text(XB + BW / 2, yc + 0.11, name, ha="center", va="center",
            color="white", fontweight="bold", fontsize=9.5)
    ax.text(XB + BW / 2, yc - 0.12, dur, ha="center", va="center",
            color="white", fontsize=8.5, style="italic")
    ax.text(XT, yc, txt, ha="left", va="center", fontsize=8.5, color=color, linespacing=1.2)

# Time arrow down the left edge
ytop, ybot = H - TOP - 0.02, 0.06
ax.annotate("", xy=(0.16, ybot), xytext=(0.16, ytop),
            arrowprops=dict(arrowstyle="->", color=COLORS["ink"], lw=1.0))
ax.text(0.08, ybot + 0.1, "time", color=COLORS["grey"], fontsize=8.5, ha="right", va="bottom",
        rotation=90)

save(fig, Path(__file__).stem, pad=0.05)
