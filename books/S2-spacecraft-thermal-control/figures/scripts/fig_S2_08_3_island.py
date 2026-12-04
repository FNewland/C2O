#!/usr/bin/env python3
"""Figure 8.3: the EOSAT-1 imager thermal island. Left: network detail. Right: imager temperature and FPA cooler floor per case, island model against the simulator. Data: analysis/ch08_imager_radiator.json."""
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

d = load("ch08_imager_radiator.json")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.6), gridspec_kw={"width_ratios": [1, 1.25]})
a1.grid(False); a1.set_axis_off(); a1.set_xlim(0, 10); a1.set_ylim(0, 10)
nodes = {"structure\n(frame)": (5, 8.6), "payload\n(imager)": (2.0, 4.8), "panel_mz\n(−Z radiator)": (8.0, 4.8), "FPA\n(controlled)": (2.0, 1.4)}
for n, (x, y) in nodes.items():
    a1.add_patch(plt.Circle((x, y), 1.05, fc="white", ec=C["blue"], lw=1.4))
    a1.text(x, y, n, ha="center", va="center", fontsize=6.8)
def link(p, q, txt, col=C["ink"], ls="-"):
    (x1, y1), (x2, y2) = nodes[p], nodes[q]
    a1.plot([x1, x2], [y1, y2], color=col, lw=1.4, ls=ls, zorder=0)
    a1.text((x1 + x2) / 2, (y1 + y2) / 2, txt, fontsize=6.6, ha="center", va="center", bbox=dict(fc="white", ec="none", pad=0.5))
k = list(nodes)
link(k[1], k[2], "1.5 W/K")
link(k[0], k[1], "0.02 W/K", C["orange"])
link(k[0], k[2], "0.04 W/K\n+ εA 0.003 m²", C["orange"])
link(k[1], k[3], "cooler lift law", C["grey"], "--")
a1.annotate("", xy=(9.6, 2.6), xytext=(8.2, 4.0), arrowprops=dict(arrowstyle="-|>", color=C["purple"]))
a1.text(9.5, 2.1, "to space\nεA 0.0207 m²", fontsize=6.6, ha="center", color=C["purple"])
w = d["WE8_1"]
cases = [("nominal_nocooler", "nominal,\ncooler off"), ("nominal_cooler", "cooler running\n(STANDBY era)"), ("hot_imaging", "hot, imaging\nall orbit")]
x = np.arange(len(cases))
a2.bar(x - 0.18, [w[c]["T_payload_C"] for c, _ in cases], 0.34, color=C["blue"], label="imager, island model")
a2.bar(x + 0.18, [w[c]["engine_payload_C"] for c, _ in cases], 0.34, color=C["light"], label="imager, simulator")
a2.plot(x, [w[c]["fpa_floor_C"] for c, _ in cases], "v", color=C["orange"], ms=7, label="FPA cooler floor")
a2.axhline(-15, color=C["orange"], ls="--", lw=1); a2.text(2.45, -13.8, "setpoint −15 °C", ha="right", fontsize=7, color=C["orange"])
a2.axhline(-3, color=C["grey"], ls=":", lw=1); a2.text(2.45, -1.8, "imaging limit −3 °C", ha="right", fontsize=7, color=C["grey"])
a2.set_xticks(x); a2.set_xticklabels([l for _, l in cases], fontsize=7.2)
a2.set_ylabel("temperature [°C]"); a2.set_ylim(-28, 45)
a2.legend(fontsize=7, loc="upper left")
a2.grid(axis="x", visible=False)
fig.tight_layout()
save(fig, "fig_S2_08_3_island")
