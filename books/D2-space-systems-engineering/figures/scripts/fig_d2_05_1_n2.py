#!/usr/bin/env python3
"""Figure 5.1 - EOSAT-1 N2 matrix with interface identifiers (data: analysis/ch05_results.json)."""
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

d = json.load(open(AN / "ch05_results.json"))["N2"]
nodes = d["nodes"]
idx = {n: i for i, n in enumerate(nodes)}
tcol = {"E": C["blue"], "D": C["green"], "M": C["brown"], "T": C["orange"], "R": C["purple"]}
cells = {}
for r in d["REG"]:
    i, j = idx[r[1]], idx[r[2]]
    cells.setdefault((i, j), []).append(r)
n = len(nodes)
fig, ax = plt.subplots(figsize=(7.2, 6.6))
for i in range(n):
    for j in range(n):
        x, y = j, n - 1 - i
        if i == j:
            ax.add_patch(plt.Rectangle((x, y), 1, 1, color=C["ink"]))
            ax.text(x + .5, y + .5, nodes[i], color="white", ha="center", va="center",
                    fontsize=9, fontweight="bold")
            continue
        rs = cells.get((i, j), [])
        ax.add_patch(plt.Rectangle((x, y), 1, 1, fill=False, ec=C["lgrey"], lw=.6))
        for k, r in enumerate(rs):
            h = 1 / max(len(rs), 1)
            ax.add_patch(plt.Rectangle((x + .04, y + 1 - (k + 1) * h + .03), .92, h - .06,
                                       color=tcol[r[3]], alpha=.85))
            short = r[0].replace("IF-", "").rsplit("-", 1)
            ax.text(x + .5, y + 1 - (k + .5) * h, f"{r[3]} -{short[1]}", color="white",
                    ha="center", va="center", fontsize=6.5)
ax.set_xlim(0, n); ax.set_ylim(0, n); ax.set_aspect("equal"); ax.axis("off")
handles = [plt.Rectangle((0, 0), 1, 1, color=v) for v in tcol.values()]
labels = ["E electrical", "D data", "M mechanical", "T thermal", "R RF"]
ax.legend(handles, labels, loc="upper center", bbox_to_anchor=(.5, -0.01), ncol=5, fontsize=8)
ax.text(0, n + .15, "Row = source, column = destination; label = type and interface number "
        "(IF-<from>-<to>-nn)", fontsize=8, color=C["grey"])
save(fig, "fig_d2_05_1_n2")
