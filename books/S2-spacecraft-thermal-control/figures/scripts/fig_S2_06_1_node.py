#!/usr/bin/env python3
"""Figure 6.1: schematic of one node of a lumped-parameter thermal network and every term of its equation (drawn from the node equation; no data)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
AN = VOL / "analysis"
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
for _f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
plt.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans", "font.size": 9.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#1f1f1f",
    "axes.labelcolor": "#1f1f1f", "xtick.color": "#1f1f1f", "ytick.color": "#1f1f1f",
    "axes.grid": True, "grid.color": "#e3e3e3", "grid.linewidth": 0.6, "legend.frameon": False,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white"})
C = {"ink": "#1f1f1f", "blue": "#1f4e79", "orange": "#c55a11", "green": "#2e7d32", "purple": "#6a1b9a",
     "gold": "#b8860b", "teal": "#00838f", "grey": "#6e6e6e", "light": "#bdbdbd", "band": "#e8eef5"}


def load(name):
    return json.loads((AN / name).read_text(encoding="utf-8"))


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")

from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
fig, ax = plt.subplots(figsize=(6.8, 3.9))
ax.grid(False); ax.set_axis_off(); ax.set_xlim(0, 10); ax.set_ylim(0, 6)
ax.add_patch(FancyBboxPatch((3.9, 2.2), 2.2, 1.6, boxstyle="round,pad=0.08", fc=C["band"], ec=C["blue"], lw=1.6))
ax.text(5.0, 3.25, "node i", ha="center", fontsize=10, weight="bold")
ax.text(5.0, 2.65, r"$C_i\,dT_i/dt$", ha="center", fontsize=10)
def arr(x1, y1, x2, y2, col, txt, tx, ty, ha="center"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12, lw=1.4, color=col))
    ax.text(tx, ty, txt, ha=ha, va="center", fontsize=8.2, color=C["ink"])
arr(1.6, 5.2, 4.1, 3.75, C["gold"], r"sun $\alpha S A \max(0,\hat n\cdot\hat s)$" "\n" r"albedo $\alpha S a F A \max(0,\hat r\cdot\hat s)$", 1.7, 5.55)
arr(8.4, 5.2, 5.9, 3.75, C["orange"], r"Earth IR $\epsilon q_{IR} F A$", 8.4, 5.55)
arr(5.0, 3.85, 5.0, 5.6, C["purple"], r"to space $\epsilon A \sigma T_i^4$", 5.15, 5.75, ha="left")
arr(1.0, 1.0, 3.9, 2.4, C["blue"], r"conduction $\Sigma_j G_{ij}(T_j - T_i)$", 1.1, 0.65, ha="left")
arr(9.0, 1.0, 6.1, 2.4, C["teal"], r"internal radiation $\Sigma_j R_{ij}\sigma(T_j^4 - T_i^4)$", 9.0, 0.65, ha="right")
arr(5.0, 0.6, 5.0, 2.15, C["green"], r"dissipation and heaters $P_i$", 5.15, 0.45, ha="left")
save(fig, "fig_S2_06_1_node")
