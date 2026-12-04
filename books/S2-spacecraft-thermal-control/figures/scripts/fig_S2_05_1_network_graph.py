#!/usr/bin/env python3
"""Figure 5.1: EOSAT-1 conduction and internal-radiation network from tcs.yaml; edge width scales with G. Data: sim/configs/eosat1/subsystems/tcs.yaml via analysis/ch06_network.py."""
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

import sys; sys.path.insert(0, str(AN))
from ch06_network import NET
pos = {"structure": (0, 0), "panel_px": (-2.7, 1.2), "panel_mx": (2.7, 1.2), "panel_py": (-2.6, -0.4),
       "panel_my": (2.6, -0.4), "panel_pz": (0, 2.3), "panel_mz": (0, -2.6), "wing_py": (-4.2, -0.4),
       "wing_my": (4.2, -0.4), "obc": (-1.0, 1.55), "battery": (-3.0, -1.8), "ttc": (1.0, 1.55),
       "payload": (0.9, -2.1), "aocs": (-0.8, -1.45), "prop": (1.5, -0.9), "thruster": (3.0, -1.6)}
fig, ax = plt.subplots(figsize=(7.2, 4.6))
ax.grid(False); ax.set_axis_off()
for c in NET["conductors"]:
    (x1, y1), (x2, y2) = pos[c["a"]], pos[c["b"]]
    g = c["g_w_per_k"]
    ax.plot([x1, x2], [y1, y2], color=C["blue"] if g >= 0.2 else C["orange"], lw=0.6 + 2.6 * g, zorder=1, solid_capstyle="round")
    ax.text((x1 + x2) / 2, (y1 + y2) / 2, f"{g:g}", fontsize=6.5, color=C["ink"], ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"), zorder=3)
for r in NET["radiative"]:
    (x1, y1), (x2, y2) = pos[r["a"]], pos[r["b"]]
    off = 0.12
    ax.plot([x1 + off, x2 + off], [y1 + off, y2 + off], color=C["grey"], lw=0.8, ls=(0, (2, 2)), zorder=0)
for n, (x, y) in pos.items():
    ext = n.startswith("panel") or n.startswith("wing")
    ax.scatter([x], [y], s=520, color="white", edgecolor=C["green"] if ext else C["ink"], lw=1.6, zorder=2)
    ax.text(x, y - 0.42, n, ha="center", va="top", fontsize=7.5, zorder=4)
ax.plot([], [], color=C["blue"], lw=2.5, label="conductor, G ≥ 0.2 W/K (width ∝ G)")
ax.plot([], [], color=C["orange"], lw=1.0, label="isolating or hinge conductor, G < 0.2 W/K")
ax.plot([], [], color=C["grey"], lw=0.8, ls=(0, (2, 2)), label="internal radiative coupling (εA)_eff")
ax.scatter([], [], s=60, color="white", edgecolor=C["green"], lw=1.4, label="node with an external surface")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.17), ncol=2, fontsize=7.5)
ax.set_xlim(-4.8, 4.8); ax.set_ylim(-3.2, 2.7)
save(fig, "fig_S2_05_1_network_graph")
