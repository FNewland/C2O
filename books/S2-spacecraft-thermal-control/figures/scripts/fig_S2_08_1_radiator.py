#!/usr/bin/env python3
"""Figure 8.1: orbit-average net heat rejected per square metre by a Z-93 radiator against its temperature, facing nadir, facing the never-sunlit +Y side and facing zenith (EOSAT-1 nadir attitude, beta -31.2 deg, nominal environment). Data: analysis/ch08_imager_radiator.json."""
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

d = load("ch08_imager_radiator.json")["fig81"]
T = d["T_C"]
fig, ax = plt.subplots(figsize=(6.4, 3.9))
for k, lab, col in (("plus_y_antisun", "+Y (never sunlit)", C["blue"]), ("zenith", "zenith (+Z)", C["green"]), ("nadir", "nadir (−Z)", C["orange"])):
    ax.plot(T, d["net"][k], color=col, lw=1.8, label=f"{lab}: back-load {d['q_back_W_m2'][k]:.0f} W/m²")
ax.plot(T, [0.92 * 5.670374419e-8 * (t + 273.15) ** 4 for t in T], color=C["grey"], lw=1, ls=":", label="ideal, no environment")
ax.axhline(0, color=C["ink"], lw=0.6)
ax.set_xlabel("radiator temperature [°C]"); ax.set_ylabel("net rejection [W/m²]")
ax.set_xlim(-40, 60)
ax.legend(fontsize=7.8, loc="upper left")
save(fig, "fig_S2_08_1_radiator")
