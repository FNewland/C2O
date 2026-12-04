#!/usr/bin/env python3
"""Figure 6.1 - change-control swim-lane (ECSS-M-ST-40C process, drawn for EOSAT-1 roles)."""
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

lanes = ["Originator\n(any engineer)", "Configuration\nmanager", "Affected\nsubsystem leads",
         "System engineer\n(CCB chair)", "PA manager", "Project\nmanager"]
steps = [  # lane, x, text, colour
    (0, 0, "Raise ECR\n(what, why,\nbaseline item)", C["grey"]),
    (1, 1, "Log, number,\nclassify\n(class 1/2)", C["teal"]),
    (2, 2, "Impact analysis:\nbudgets, ICDs,\nverification", C["blue"]),
    (3, 3, "CCB:\napprove / reject /\ndefer", C["ink"]),
    (4, 3, "PA view:\nNCR/RFW link,\nsafety", C["green"]),
    (5, 3, "Cost and\nschedule\nconsent", C["gold"]),
    (1, 4, "Update baseline:\ntag, CIDL,\nstatus record", C["teal"]),
    (2, 5, "Implement and\nverify the change", C["blue"]),
    (1, 6, "Close ECR;\nnotify all\nholders", C["teal"]),
]
fig, ax = plt.subplots(figsize=(7.6, 4.2))
nl = len(lanes)
for k, l in enumerate(lanes):
    y = nl - 1 - k
    ax.axhspan(y, y + 1, color=C["band"] if k % 2 == 0 else "white", zorder=0)
    ax.text(-0.15, y + .5, l, ha="right", va="center", fontsize=7.5)
pos = {}
for i, (ln, x, t, col) in enumerate(steps):
    y = nl - 1 - ln
    ax.add_patch(plt.Rectangle((x + .06, y + .1), .88, .8, color=col, alpha=.9))
    ax.text(x + .5, y + .5, t, ha="center", va="center", fontsize=6.3, color="white")
    pos[i] = (x + .5, y + .5)
for a, b in [(0, 1), (1, 2), (2, 3), (4, 3), (5, 3), (3, 6), (6, 7), (7, 8)]:
    ax.annotate("", xy=pos[b], xytext=pos[a],
                arrowprops=dict(arrowstyle="->", lw=.8, color=C["ink"], shrinkA=18, shrinkB=18))
ax.set_xlim(-.05, 7); ax.set_ylim(0, nl); ax.axis("off")
save(fig, "fig_d2_06_1_change_flow")
