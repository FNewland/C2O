#!/usr/bin/env python3
"""Figure 5.2: radiating-fin efficiency against the fin parameter N_c, nonlinear (solve_bvp) and linearised tanh(mL)/mL, with the +X panel cases. Data: analysis/ch05_fin_panel.json."""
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

d = load("ch05_fin_panel.json")
cv = d["eta_curve"]
Nc = [c["Nc"] for c in cv]
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.semilogx(Nc, [c["eta_nonlinear"] for c in cv], color=C["blue"], lw=2, label="radiating fin, nonlinear (numerical)")
ax.semilogx(Nc, [c["eta_linear"] for c in cv], color=C["orange"], lw=1.4, ls="--", label=r"linearised: $\tanh(mL)/(mL)$")
for tag, lab, dy in (("al_1mm", "+X panel, 1 mm Al skin", 0.06), ("pcb_2x1oz", "+X panel, PCB only", 0.06)):
    ax.scatter([d[tag]["Nc"]], [d[tag]["eta_nonlinear"]], color=C["ink"], zorder=5, s=22)
    ax.annotate(f"{lab}\nη = {d[tag]['eta_nonlinear']:.2f}", (d[tag]["Nc"], d[tag]["eta_nonlinear"]),
                xytext=(8, 8), textcoords="offset points", fontsize=7.5)
ax.set_xlabel(r"fin parameter $N_c = \epsilon\sigma T_b^3 L^2/(kt)$")
ax.set_ylabel("fin efficiency η")
ax.set_ylim(0, 1.05)
ax.legend(loc="lower left", fontsize=8)
save(fig, "fig_S2_05_2_fin")
