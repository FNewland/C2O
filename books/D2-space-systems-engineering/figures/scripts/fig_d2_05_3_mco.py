#!/usr/bin/env python3
"""Figure 5.3 - Mars Climate Orbiter interface chain (redrawn from the facts of MCO-MIB, 1999)."""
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

d = json.load(open(AN / "ch05_results.json"))["MCO"]
boxes = [
    ("Spacecraft\nmomentum\ndesaturations", C["grey"]),
    ("Ground\nsoftware\nSM_FORCES\n(lbf s out)", C["orange"]),
    ("Small-forces\nfile (SIS:\nN s required)", C["orange"]),
    ("Navigation\nmodel\n(read as N s)", C["blue"]),
    ("Course\ncorrections\n(TCM-5\nnot flown)", C["blue"]),
    ("Periapsis\nat MOI ~57 km\n(80 km\nsurvivable)", C["ink"]),
]
fig, ax = plt.subplots(figsize=(8.4, 2.4))
w, gap = 1.1, .3
for k, (t, col) in enumerate(boxes):
    x = k * (w + gap)
    ax.add_patch(plt.Rectangle((x, 0), w, 1, color=col, alpha=.9))
    ax.text(x + w / 2, .5, t, color="white", ha="center", va="center", fontsize=7.2)
    if k:
        ax.annotate("", xy=(x, .5), xytext=(x - gap, .5),
                    arrowprops=dict(arrowstyle="->", color=C["ink"], lw=1))
x2 = 1 * (w + gap) + w + gap / 2
ax.text(x2, 1.18, f"unit mismatch at the interface: factor {d['factor']:.2f}", ha="center",
        fontsize=7.5, color=C["orange"])
ax.set_xlim(-.05, 6 * (w + gap)); ax.set_ylim(-.15, 1.4); ax.axis("off")
save(fig, "fig_d2_05_3_mco")
