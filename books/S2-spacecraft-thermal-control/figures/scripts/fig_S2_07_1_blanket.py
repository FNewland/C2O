#!/usr/bin/env python3
"""Figure 7.1: schematic cross-section of a multilayer insulation blanket (not to scale), drawn from the construction described in NASA/TP-1999-209263; no data."""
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

fig, ax = plt.subplots(figsize=(6.8, 3.4))
ax.grid(False); ax.set_axis_off(); ax.set_xlim(0, 10); ax.set_ylim(-0.3, 5.0)
ax.add_patch(plt.Rectangle((0.5, 0.2), 9.0, 0.45, fc="#9e9e9e", ec=C["ink"]))
ax.text(5, 0.42, "structure or unit wall", ha="center", va="center", fontsize=8, color="white")
y = 0.95
for k in range(8):
    ax.plot([0.8, 9.2], [y, y], color=C["gold"], lw=1.6)
    if k < 7:
        xs = np.linspace(0.9, 9.1, 60)
        ax.plot(xs, y + 0.18 + 0.06 * np.sin(xs * 9), color=C["grey"], lw=0.6)
    y += 0.36
ax.plot([0.6, 9.4], [y, y], color=C["blue"], lw=3)
ax.text(9.55, y, "outer cover (e.g. Kapton or beta cloth)", va="center", fontsize=7.8)
ax.text(9.55, 1.9, "reflector layers\n(aluminised film, ε ≈ 0.03)", va="center", fontsize=7.8)
ax.text(9.55, 1.15, "spacer net between layers", va="center", fontsize=7.8)
ax.plot([0.6, 9.4], [0.82, 0.82], color=C["blue"], lw=2)
ax.text(9.55, 0.82, "inner cover", va="center", fontsize=7.8)
ax.plot([4.2, 4.2], [0.65, y + 0.05], color=C["ink"], lw=1.2)
ax.text(4.25, y + 0.25, "stitch, pin or tape: a conduction path", fontsize=7.6, ha="center")
ax.annotate("", xy=(2.0, 0.65), xytext=(2.0, y + 0.6), arrowprops=dict(arrowstyle="-|>", color=C["orange"], lw=1.4))
ax.text(1.9, y + 0.75, "heat leak q", fontsize=7.8, color=C["orange"], ha="center")
ax.plot([7.3, 7.3], [0.95, y], color="white", lw=4)
ax.text(7.3, y + 0.25, "vent/perforation", fontsize=7.6, ha="center")
ax.set_xlim(0, 13.2)
save(fig, "fig_S2_07_1_blanket")
