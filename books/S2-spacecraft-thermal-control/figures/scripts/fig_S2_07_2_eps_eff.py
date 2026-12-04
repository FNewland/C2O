#!/usr/bin/env python3
"""Figure 7.2: effective emittance against number of reflector layers, ideal radiation-only result and the NASA-CR-134477 layer-density correlation at 10, 20 and 30 layers/cm, boundaries 290 K and 250 K. Data: analysis/ch07_mli.json."""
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

d = load("ch07_mli.json")["curve"]
fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.semilogy(d["N"], d["ideal"], color=C["ink"], lw=2, label="ideal shields, ε = 0.031")
for k, col in (("10", C["blue"]), ("20", C["green"]), ("30", C["orange"])):
    ax.semilogy(d["N"], d[f"lockheed_{k}"], color=col, lw=1.4, ls="--", label=f"CR-134477 Eq. 4-14, {k} layers/cm")
ax.axhspan(0.01, 0.05, color=C["band"], zorder=0)
ax.text(58, 0.013, "range often assumed for small, penetrated blankets", ha="right", fontsize=7.5, color=C["grey"])
ax.set_xlabel("number of reflector layers $N_s$"); ax.set_ylabel(r"effective emittance $\epsilon^*$")
ax.set_xlim(1, 60); ax.set_ylim(1e-4, 0.1)
ax.legend(fontsize=7.8, loc="upper right")
save(fig, "fig_S2_07_2_eps_eff")
