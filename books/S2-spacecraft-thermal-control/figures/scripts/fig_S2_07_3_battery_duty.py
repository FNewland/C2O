#!/usr/bin/env python3
"""Figure 7.3: battery heater duty in the cold-season load shed (heater lines on): as configured, with the battery's own radiation added, and with that radiation blanketed; right, the battery temperature over one orbit. Data: analysis/ch07_mli.json."""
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

d = load("ch07_mli.json")["WE7_3"]
v = d["variants"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.4), gridspec_kw={"width_ratios": [1, 1.4]})
labs = ["configured\n(conduction only)", "with battery\nradiation", "radiation\nblanketed"]
keys = ["configured", "with_radiation", "blanketed"]
vals = [100 * v[k]["duty_battery"] for k in keys]
a1.bar(range(3), vals, color=[C["blue"], C["orange"], C["green"]], width=0.6)
for i, x in enumerate(vals):
    a1.text(i, x + 1.5, f"{x:.0f} %", ha="center", fontsize=8)
a1.axhline(70, color=C["ink"], ls="--", lw=1)
a1.text(2.45, 71.5, "GEVS 70 %", ha="right", fontsize=7.5)
a1.axhline(100 * d["engine_cold_htr"]["duty"], color=C["grey"], ls=":", lw=1)
a1.text(-0.4, 100 * d["engine_cold_htr"]["duty"] + 1.5, "simulator", fontsize=7.2, color=C["grey"])
a1.set_xticks(range(3)); a1.set_xticklabels(labs, fontsize=7.3)
a1.set_ylabel("battery heater duty [%]"); a1.set_ylim(0, 85)
a1.grid(axis="x", visible=False)
n = len(v["configured"]["battery_trace_C"])
t = np.arange(n) / n * 94.49
for k, col in zip(keys, [C["blue"], C["orange"], C["green"]]):
    a2.plot(t, v[k]["battery_trace_C"], color=col, lw=1.2)
a2.set_xlabel("time from orbit noon [min]"); a2.set_ylabel("battery [°C]")
a2.axhline(5, color=C["grey"], lw=0.6); a2.axhline(10, color=C["grey"], lw=0.6)
a2.text(1, 10.25, "thermostat OFF +10 °C", fontsize=7); a2.text(1, 4.1, "ON +5 °C", fontsize=7)
fig.tight_layout()
save(fig, "fig_S2_07_3_battery_duty")
