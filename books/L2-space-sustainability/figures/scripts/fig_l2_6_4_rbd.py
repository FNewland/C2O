#!/usr/bin/env python3
"""Figure 6.4 - disposal-chain reliability block diagram with the assumed unit reliabilities at end of mission (analysis/ch06_disposal_trade.out.json, WE 6.5)."""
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
d = jload("ch06_disposal_trade.out.json")["WE6_5"]
names = ["Propulsion", "AOCS\ninertial hold", "EPS", "OBC\n(2, cold)", "TT&C\n(2 transp.)", "No disabling\nimpact"]
vals = list(d["units_R_2yr"].values())
fig, ax = plt.subplots(figsize=(7.2, 2.3))
ax.set_xlim(0, 10.8); ax.set_ylim(0, 2.4); ax.axis("off")
x = 0.6
ax.text(0.0, 1.22, "in", fontsize=8, va="center")
for i, (n, v) in enumerate(zip(names, vals)):
    box(ax, x, 0.75, 1.3, 0.95, f"{n}\nR = {v:.3f}", fs=7.2)
    arrow(ax, x - 0.3, 1.22, x, 1.22)
    x += 1.6
arrow(ax, x - 0.3, 1.22, x + 0.0, 1.22)
ax.text(x + 0.05, 1.22, "disposed", fontsize=8, va="center")
ax.text(0.5, 0.25, f"Series product at end of mission (2 yr): P = {d['P_disposal_2yr']:.3f}; "
        f"after a one-year extension: {d['P_disposal_3yr_extension']:.3f}; requirement > 0.90",
        fontsize=8, color=C["ink"])
ax.text(0.5, 2.1, "Unit reliabilities are assumptions pending D4; redundant pairs are shown as one block", fontsize=7.5, color=C["grey"])
save(fig, "fig_l2_6_4_rbd")
