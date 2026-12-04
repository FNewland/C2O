#!/usr/bin/env python3
"""Figure 6.2 - perigee after each of the six NOM-014 disposal burns and after the depletion burn (analysis/ch06_disposal_trade.out.json, ch07_passivation.out.json)."""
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
d = jload("ch06_disposal_trade.out.json")["burns"]
p7 = jload("ch07_passivation.out.json")["propellant"]
per = d["perigee_after_each_km"] + [p7["perigee_after_depletion_km"]]
x = list(range(len(per)))
fig, ax = plt.subplots(figsize=(6.4, 3.0))
ax.step(x, per, where="post", color=C["blue"])
ax.plot(x, per, "o", color=C["blue"], ms=4)
ax.plot(x[-1], per[-1], "o", color=C["orange"], ms=5)
ax.axhline(513, color=C["grey"], ls="--", lw=0.8); ax.text(0.1, 516, "apogee held at 513 km", fontsize=7.5, color=C["grey"])
for i, p in enumerate(per):
    ax.text(i + 0.08, p - 9, f"{p:.0f}", fontsize=7.5)
ax.set_xticks(x, ["start"] + [f"burn {k}" for k in range(1, 7)] + ["depletion"], fontsize=7.5)
ax.set_ylabel("Perigee altitude (km)"); ax.set_ylim(350, 530)
save(fig, "fig_l2_6_2_burns")
