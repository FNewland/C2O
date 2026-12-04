#!/usr/bin/env python3
"""Figure 5.3: node time constants of the EOSAT-1 network at 288 K. Data: analysis/ch06_stiffness.json (tau from ch06_network.Model.taus)."""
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

d = load("ch06_stiffness.json")
items = sorted(d["tau_s"].items(), key=lambda kv: kv[1])
fig, ax = plt.subplots(figsize=(6.4, 4.0))
y = np.arange(len(items))
cols = [C["green"] if n.startswith(("panel", "wing")) else C["blue"] for n, _ in items]
ax.barh(y, [v for _, v in items], color=cols, height=0.62)
ax.set_xscale("log")
ax.set_yticks(y); ax.set_yticklabels([n for n, _ in items], fontsize=8)
for yi, (n, v) in zip(y, items):
    ax.text(v * 1.05, yi, f"{v:.0f} s", va="center", fontsize=7)
P = 5669.0
ax.axvline(P, color=C["orange"], lw=1.2, ls="--")
ax.text(P * 0.97, len(items) - 0.6, "one orbit\n(94.5 min)", ha="right", va="top", fontsize=7.5, color=C["orange"])
ax.set_xlabel(r"time constant $\tau = C/(\Sigma G + 4\sigma T^3(\Sigma R + \epsilon A))$  [s]")
ax.set_xlim(40, 12000)
ax.grid(axis="y", visible=False)
save(fig, "fig_S2_05_3_tau")
