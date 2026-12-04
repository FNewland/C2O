#!/usr/bin/env python3
"""Figure 7.2 - battery state of charge after EOL-001 opens the charge path, two load cases, with and without the arrays carrying the bus in sunlight (analysis/ch07_passivation.out.json)."""
# Licence: MIT (code), CC BY 4.0 (figure). Writes figures/out/<name>.png at 200 dpi.
import json
import math
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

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
     "lgrey": "#d0d0d0", "band": "#e8eef5", "band2": "#fdf0e6", "red": "#b71c1c"}


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")


def jload(name):
    return json.load(open(AN / name, encoding="utf-8"))


def box(ax, x, y, w, h, text, fc="#e8eef5", ec="#1f4e79", fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.015",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color="#1f1f1f", wrap=True)


def arrow(ax, x0, y0, x1, y1, color="#444444"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.0, shrinkA=0, shrinkB=0))
d = jload("ch07_passivation.out.json")["discharge_series"]
fig, ax = plt.subplots(figsize=(6.6, 3.2))
sty = {"7.5W_eclipse_only": (C["blue"], "-", "7.5 W (OBC + receiver), eclipse only"),
       "7.5W_continuous": (C["blue"], "--", "7.5 W, continuous"),
       "19.5W_eclipse_only": (C["orange"], "-", "19.5 W (with both heaters on), eclipse only"),
       "19.5W_continuous": (C["orange"], "--", "19.5 W, continuous")}
for k, (c, ls, lab) in sty.items():
    ax.plot(d[k]["t_h"], d[k]["soc"], color=c, ls=ls, lw=1.2, label=f"{lab}: {d[k]['t_empty_h']} h")
ax.set_xlabel("Time after the charge path opens (h)"); ax.set_ylabel("State of charge (%)")
ax.set_xlim(0, 28); ax.set_ylim(0, 75)
ax.legend(fontsize=7, loc="upper right")
save(fig, "fig_l2_7_2_discharge")
