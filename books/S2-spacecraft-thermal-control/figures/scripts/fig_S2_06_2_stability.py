#!/usr/bin/env python3
"""Figure 6.2: explicit Euler on the two-node problem (panel_pz on the structure) at 0.9, 1.0 and 1.1 times the exact stability limit, against the exact solution. Data: analysis/ch06_stiffness.json."""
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

d = load("ch06_stiffness.json")["two_node"]
fig, ax = plt.subplots(figsize=(6.6, 3.8))
ax.plot(d["exact"]["t_s"], d["exact"]["x1_K"], color=C["ink"], lw=2, label="exact")
sty = {"0.9": (C["blue"], "o"), "1.0": (C["green"], "s"), "1.1": (C["orange"], "^")}
for f, r in d["runs"].items():
    col, mk = sty[f]
    ax.plot(r["t_s"], r["x1_K"], color=col, lw=1.0, marker=mk, ms=3.5,
            label=fr"explicit, $\Delta t$ = {float(f):.1f} × limit ({r['dt_s']:.0f} s)")
ax.set_xlim(0, 3000); ax.set_ylim(-16, 16)
ax.axhline(0, color=C["grey"], lw=0.6)
ax.set_xlabel("time [s]"); ax.set_ylabel("panel_pz departure from equilibrium [K]")
ax.legend(fontsize=7.8, loc="lower left")
save(fig, "fig_S2_06_2_stability")
