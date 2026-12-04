#!/usr/bin/env python3
"""Figure 6.3 - baselines and the configuration items they control, SRR to ORR (X-10)."""
# Licence: MIT (code), CC BY 4.0 (figure). Writes figures/out/<name>.png at 200 dpi.
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = pathlib.Path(__file__).resolve().parent
VOL = HERE.parents[1]
ROOT = VOL.parents[1]
AN = VOL / "analysis"
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
for f in sorted((ROOT / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9, "axes.edgecolor": "#444444",
    "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white",
    "axes.facecolor": "white", "savefig.facecolor": "white", "legend.frameon": False,
})
C = {"ink": "#1f1f1f", "blue": "#1f4e79", "orange": "#c55a11", "green": "#2e7d32",
     "purple": "#6a1b9a", "gold": "#b8860b", "teal": "#00838f", "grey": "#6e6e6e",
     "lgrey": "#d0d0d0", "band": "#e8eef5", "band2": "#fdf0e6", "brown": "#8d6e63"}


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")

bl = [("Functional\nbaseline", "SRR", ["Mission and system\nrequirements (MR, SR)", "Launch mass\nSR-MASS-001",
                                        "Interface\nidentification (IID)"]),
      ("Allocated\nbaseline", "PDR", ["Subsystem specs\nand IRDs", "Budgets and\nallocations", "ICD issue 1"]),
      ("Design\nbaseline", "CDR", ["Drawings, models,\nsubsystems/*.yaml", "ICD issue 2", "Flight software\nrequirements"]),
      ("As-built\nbaseline", "AR", ["Measured mass\nand power", "Software build\nand tag", "RFDs, RFWs,\nclosed NCRs"]),
      ("Operational\nbaseline", "ORR", ["73 procedures,\nTM/TC database", "On-board\nparameter tables", "Number log\n(commit-stamped)"])]
fig, ax = plt.subplots(figsize=(7.6, 3.6))
for k, (name, rv, cis) in enumerate(bl):
    x = k * 1.5
    ax.add_patch(plt.Rectangle((x, 2.2), 1.3, .8, color=C["blue"], alpha=.9))
    ax.text(x + .65, 2.6, f"{name}\n({rv})", ha="center", va="center", color="white", fontsize=7.2)
    for j, c in enumerate(cis):
        y = 1.45 - j * .62
        ax.add_patch(plt.Rectangle((x + .05, y), 1.2, .52, fc=C["band"], ec=C["blue"], lw=.5))
        ax.text(x + .65, y + .26, c, ha="center", va="center", fontsize=6.2)
    ax.plot([x + .65, x + .65], [2.2, 1.97], color=C["blue"], lw=.8)
    if k:
        ax.annotate("", xy=(x, 2.6), xytext=(x - .2, 2.6), arrowprops=dict(arrowstyle="->", lw=.9))
ax.set_xlim(-.05, 7.4); ax.set_ylim(.1, 3.1); ax.axis("off")
save(fig, "fig_d2_06_3_baselines")
