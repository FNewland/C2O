#!/usr/bin/env python3
"""Figure 1.1 -- three dimensions of space sustainability and the instruments acting on each.
Block diagram, no data. Instruments named are those of SOURCES.md (UNLTS2019, UNSDMG2010,
IADC2025, ECSSUAS10C, ESSBSTU007, ESSBSTU004, FCC2274, ISEDSMSE00926, DQSCRP17, ESALCAHB,
SSR2021, ZeroDebrisCharter2024)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l2_fig_early_common as c  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

c.apply_style()
C = c.COLORS
fig, ax = plt.subplots(figsize=(7.2, 4.6))
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
ax.axis("off")


def box(x, y, w, h, title, body, col, fill):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc=fill, ec=col, lw=1.2))
    ax.text(x + w / 2, y + h - 0.32, title, ha="center", va="top", fontsize=9.5,
            fontweight="bold", color=col)
    ax.text(x + w / 2, y + h - 0.95, body, ha="center", va="top", fontsize=7.1,
            color=C["ink"], linespacing=1.35)


# top: shared umbrella
ax.add_patch(FancyBboxPatch((0.3, 6.75), 11.4, 0.95, boxstyle="round,pad=0.02,rounding_size=0.15",
                            fc=C["band"], ec=C["accent"], lw=1.0))
ax.text(6.0, 7.22, "UN Long-term Sustainability Guidelines (2019): use space indefinitely, "
        "with equitable access,\nwhile preserving the environment for future generations",
        ha="center", va="center", fontsize=8.2, color=C["ink"])

cols = [C["accent"], C["accent_2"], C["accent_3"]]
fills = ["#f3f7fb", C["band_2"], "#eef6ee"]
xs = [0.3, 4.2, 8.1]
titles = ["Orbital environment", "Earth's environment", "Sky and spectrum"]
bodies = [
    "debris release, break-ups,\ncollisions, disposal,\ntrackability, data sharing\n\n"
    "Pressure: crowding of\nshells, cascade risk",
    "launch emissions, re-entry\ncasualty risk, deposition of\nre-entry products, manufacturing\n\n"
    "Pressure: atmosphere,\nozone, people on the ground",
    "brightness and streaks,\nradio emissions and sidelobes,\ncessation of emissions\n\n"
    "Pressure: astronomy,\nradio astronomy, the night sky",
]
for x, t, b, col, fl in zip(xs, titles, bodies, cols, fills):
    box(x, 2.55, 3.6, 3.9, t, b, col, fl)
    ax.annotate("", xy=(x + 1.8, 6.45), xytext=(x + 1.8, 6.75),
                arrowprops=dict(arrowstyle="-", color=C["grey"], lw=0.8))

inst = [
    "IADC Rev. 4, UN debris guidelines,\nISO 24113 / ECSS-U-AS-10C,\nESSB-ST-U-007, FCC 22-74,\nISED SMSE-009-26",
    "ESSB-ST-U-004 (casualty 1e-4),\nIADC 5.3.2, ESA LCA handbook\n(ESSB-HB-U-005)",
    "ESSB-ST-U-007 5.6, Dark and\nQuiet Skies recommendations,\nITU Radio Regulations",
]
for x, t, col in zip(xs, inst, cols):
    ax.add_patch(FancyBboxPatch((x, 0.75), 3.6, 1.5, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc="white", ec=col, lw=0.8, ls="--"))
    ax.text(x + 1.8, 1.5, t, ha="center", va="center", fontsize=6.9, color=C["ink"], linespacing=1.3)
    ax.annotate("", xy=(x + 1.8, 2.55), xytext=(x + 1.8, 2.25),
                arrowprops=dict(arrowstyle="->", color=col, lw=0.9))
ax.text(6.0, 0.28, "Across all three: Space Sustainability Rating, Zero Debris Charter, "
        "insurers' and investors' conditions", ha="center", va="center", fontsize=7.6,
        color=C["grey"], style="italic")
c.save(fig, "fig_l2_1_1_dimensions")
