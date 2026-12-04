#!/usr/bin/env python3
"""Figure 6.4: EOSAT-1 node temperatures over one orbit, nominal (cooler off), beta -30.44 deg: the book's implicit solver against the simulator's explicit solver with identical inputs. Data: analysis/ch06_network.json."""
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

d = load("ch06_network.json")["trace_nominal_nocooler"]
t = np.array(d["t_s"]) / 60
lit = np.array(d["lit"])
fig, ax = plt.subplots(figsize=(7.0, 4.0))
ecl = t[lit < 0.5]
ax.axvspan(ecl.min(), ecl.max(), color=C["band"], zorder=0)
ax.text((ecl.min() + ecl.max()) / 2, 27, "eclipse", ha="center", fontsize=8, color=C["grey"])
for n, col in (("panel_my", C["orange"]), ("aocs", C["purple"]), ("obc", C["blue"]), ("structure", C["ink"]),
               ("payload", C["teal"]), ("battery", C["green"]), ("panel_py", C["gold"])):
    ax.plot(t, d["book"][n], color=col, lw=1.8, label=n)
    ax.plot(t, d["sim"][n], color="white", lw=0.8, ls=(0, (2, 2)))
ax.plot([], [], color=C["grey"], lw=1.8, label="book solver (solid)")
ax.plot([], [], color=C["grey"], lw=0.8, ls=(0, (2, 2)), label="simulator solver (dashed overlay)")
ax.set_xlabel("time from orbit noon [min]"); ax.set_ylabel("temperature [°C]")
ax.set_xlim(0, t.max()); ax.set_ylim(-8, 29)
ax.legend(fontsize=7.2, ncol=3, loc="lower left")
save(fig, "fig_S2_06_4_vs_sim")
