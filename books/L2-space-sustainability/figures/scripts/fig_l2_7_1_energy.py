#!/usr/bin/env python3
"""Figure 7.1 - stored energy on EOSAT-1 by source at the start of passivation, log scale (analysis/ch07_passivation.out.json)."""
# Licence: MIT (code), CC BY 4.0 (figure). Writes figures/out/<name>.png at 200 dpi.
import json
import math
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

HERE = pathlib.Path(__file__).resolve().parent
VOL = HERE.parents[1]
ROOT = VOL.parents[1]
AN = VOL / "analysis"
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
for f in sorted((ROOT / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9, "axes.edgecolor": "#444444",
    "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white",
    "axes.facecolor": "white", "savefig.facecolor": "white", "legend.frameon": False,
})
C = {"ink": "#1f1f1f", "blue": "#1f4e79", "orange": "#c55a11", "green": "#2e7d32",
     "purple": "#6a1b9a", "gold": "#b8860b", "teal": "#00838f", "grey": "#6e6e6e",
     "lgrey": "#d0d0d0", "band": "#e8eef5", "band2": "#fdf0e6", "red": "#b71c1c"}


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")


def jload(name):
    return json.load(open(AN / name, encoding="utf-8"))


def box(ax, x, y, w, h, text, fc="#e8eef5", ec="#1f4e79", fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.015",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color="#1f1f1f", wrap=True)


def arrow(ax, x0, y0, x1, y1, color="#444444"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.0, shrinkA=0, shrinkB=0))
d = jload("ch07_passivation.out.json")
items = [("Battery, 100 % SoC", d["battery"]["E_full_kJ"] * 1e3, C["blue"]),
         ("Battery, 70 % (EOL-001 start)", d["battery"]["E_at_70pct_kJ"] * 1e3, C["blue"]),
         ("Former module: propellant, 44 g\nafter disposal (jet-energy bound)", d["propellant"]["after_disposal_44g_lower_bound_kJ"] * 1e3, C["orange"]),
         ("Former module: propellant\nresidue, 5 g (lower bound)", d["propellant"]["residue_5g_lower_bound_kJ"] * 1e3, C["orange"]),
         ("Former module: pressurant 9.33 bar,\n560 cm$^3$ (isentropic bound, N$_2$)", d["pressurant"]["EOL"]["E_isentropic_vacuum_N2_J"], C["green"]),
         ("Four wheels at 5 500 rpm", d["wheels"]["total_J_5500rpm"], C["purple"]),
         ("Four wheels at 1 200 rpm bias", d["wheels"]["total_J_1200rpm"], C["purple"])]
fig, ax = plt.subplots(figsize=(6.6, 3.3))
y = list(range(len(items)))[::-1]
ax.barh(y, [v for _, v, _ in items], color=[c for *_, c in items], height=0.6)
for yy, (_, v, _) in zip(y, items):
    ax.text(v * 1.3, yy, (f"{v/1e3:.1f} kJ" if v >= 1e3 else (f"{v:.0f} J" if v >= 10 else f"{v:.2f} J")), va="center", fontsize=7.5)
ax.set_yticks(y, [n for n, _, _ in items], fontsize=7.5)
ax.set_xscale("log"); ax.set_xlim(0.5, 5e6)
ax.set_xlabel("Stored energy (J)")
save(fig, "fig_l2_7_1_energy")
