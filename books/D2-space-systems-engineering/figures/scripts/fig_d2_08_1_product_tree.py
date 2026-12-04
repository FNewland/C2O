#!/usr/bin/env python3
"""Figure 8.1 - EOSAT-1 product tree with configuration-item numbers (data: ch08_results.json)."""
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

t = json.load(open(AN / "ch08_results.json"))["8A"]["tree"]
root = list(t)[0]
l2 = t[root]
import textwrap
fig, ax = plt.subplots(figsize=(9.6, 5.2))
n = len(l2)
w = 1.0
ax.add_patch(plt.Rectangle((n * w / 2 - 1.5, 4.3), 3.0, .45, color=C["ink"]))
ax.text(n * w / 2, 4.525, root, color="white", ha="center", va="center", fontsize=8, fontweight="bold")
ax.plot([.5 * w, (n - .5) * w], [4.05, 4.05], color=C["ink"], lw=.8)
ax.plot([n * w / 2, n * w / 2], [4.3, 4.05], color=C["ink"], lw=.8)
for i, (k, items) in enumerate(l2.items()):
    x = i * w
    ax.plot([x + .5, x + .5], [4.05, 3.85], color=C["ink"], lw=.8)
    ax.add_patch(plt.Rectangle((x + .04, 3.35), .92, .5, color=C["blue"]))
    num, name = k.split(" ", 1)
    name = name.split(" (")[0]
    ax.text(x + .5, 3.6, num + "\n" + textwrap.fill(name, 14), color="white", ha="center", va="center", fontsize=6)
    for j, it in enumerate(items):
        y = 3.05 - j * .42
        n3, nm = it.split(" ", 1)
        ax.add_patch(plt.Rectangle((x + .08, y - .17), .84, .36, fc=C["band"], ec=C["blue"], lw=.4))
        ax.text(x + .5, y + .01, n3 + "\n" + textwrap.fill(nm, 17), ha="center", va="center", fontsize=5.2)
ax.set_xlim(0, n * w); ax.set_ylim(-.15, 4.85); ax.axis("off")
save(fig, "fig_d2_08_1_product_tree")
