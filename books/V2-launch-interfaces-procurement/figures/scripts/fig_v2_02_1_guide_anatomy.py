#!/usr/bin/env python3
"""Fig 2.1 -- anatomy of a launch vehicle user's guide: the six functional parts common to
[SXFUG], [SXRPUG] and [VEGACUM], drawn from their section headings (no content reproduced)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
for f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#1f1f1f", "axes.labelcolor": "#1f1f1f", "figure.facecolor": "white",
    "axes.facecolor": "white", "savefig.facecolor": "white", "axes.grid": False})
C = {"ink": "#1f1f1f", "a1": "#1f4e79", "a2": "#c55a11", "a3": "#2e7d32", "a4": "#6a1b9a",
     "grey": "#6e6e6e", "lg": "#bdbdbd", "band": "#e8eef5", "band2": "#fdf0e6"}
def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")
from matplotlib.patches import FancyBboxPatch
parts = [
    ("Performance and orbits", "capacity vs orbit, injection accuracy,\nseparation conditions", "Ch 1, 13"),
    ("Payload interfaces", "adapter or dispenser, volume,\nelectrical and RF links", "Ch 4, 5"),
    ("Environments", "quasi-static, sine, random, acoustic,\nshock, pressure, thermal, EMC", "Ch 3"),
    ("Safety", "hazardous systems, pressure vessels,\nbatteries, inhibits, data package", "Ch 7-10"),
    ("Mission integration", "documents, reviews, milestones,\nresponsibilities", "Ch 5, 6, 11"),
    ("Launch campaign", "facilities, transport, schedule,\nfinal operations", "Ch 12"),
]
guides = ["Dedicated-launch guide\n(e.g. Falcon user's guide)", "Rideshare guide\n(e.g. SpaceX rideshare)", "European user's manual\n(e.g. Vega C)"]
fig, ax = plt.subplots(figsize=(7.6, 4.6)); ax.set_axis_off(); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
y0 = 0.86
for i, (h, d, ch) in enumerate(parts):
    y = y0 - i * 0.14
    ax.add_patch(FancyBboxPatch((0.30, y - 0.05), 0.55, 0.10, boxstyle="round,pad=0.005", fc=C["band"], ec=C["a1"], lw=1))
    ax.text(0.32, y + 0.015, h, fontsize=8.6, weight="semibold", va="center", color=C["ink"])
    ax.text(0.32, y - 0.025, d.replace("\n", " "), fontsize=7.0, va="center", color=C["grey"])
    ax.text(0.865, y, "Ch " + ch.replace("Ch ", ""), fontsize=7.6, va="center", color=C["a2"])
for j, g in enumerate(guides):
    y = 0.75 - j * 0.25
    ax.add_patch(FancyBboxPatch((0.01, y - 0.06), 0.22, 0.12, boxstyle="round,pad=0.005", fc="white", ec=C["grey"], lw=1))
    ax.text(0.12, y, g, fontsize=7.6, ha="center", va="center")
    for i in range(len(parts)):
        ax.plot([0.235, 0.295], [y, y0 - i * 0.14], color=C["lg"], lw=0.6)
ax.text(0.01, 0.0, "Every guide carries all six parts; the order, depth and names differ. A rideshare guide adds dispenser and co-passenger rules.", fontsize=7.2, color=C["grey"])
save(fig, "fig_v2_02_1_guide_anatomy")
