#!/usr/bin/env python3
"""Figure 8.3 - EOSAT-1 demise screen: ratio of absorbed heat to the heat needed to demise, by component, for heating x0.6, x1.0 and x1.4, with the titanium-tank variant (analysis/ch08_demise_screen.out.json)."""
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
import numpy as np
d = jload("ch08_demise_screen.out.json")
sens = d["heat_factor_sensitivity_demise_ratio"]
names = list(sens["x1.0"].keys())
short = ["Al tank (X-3)", "Steel flywheel x4 (X-5)", "Glass element x3 (X-4)", "MTQ core x3", "18650 cell x8", "Al rail"]
fig, ax = plt.subplots(figsize=(6.6, 3.3))
y = np.arange(len(names) + 1)[::-1]
w = 0.25
for k, (key, col) in enumerate((("x0.6", C["lgrey"]), ("x1.0", C["blue"]), ("x1.4", C["teal"]))):
    vals = [sens[key][n] for n in names]
    ax.barh(y[1:] + (1 - k) * w, vals, height=w, color=col, label=f"heating {key}")
ti = d["WE8_3"]
ax.barh(y[0] + 0.0, ti["Ti"]["demise_ratio"], height=w, color=C["orange"], label="Ti tank 1.0 mm (x1.0)")
ax.barh(y[0] - w, ti["Ti_2mm"]["demise_ratio"], height=w, color=C["gold"], label="Ti tank 2.0 mm (x1.0)")
ax.axvline(1.0, color=C["red"], lw=1.0); ax.text(1.01, y[0] + 0.45, "demises", fontsize=7.5, color=C["red"])
ax.set_yticks(list(y[1:]) + [y[0]], short + ["Ti tank variant (WE 8.3)"], fontsize=7.5)
ax.set_xlim(0, 1.25); ax.set_xlabel("Absorbed heat / heat to demise (capped at 1)")
ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.45, -0.17), ncol=3)
save(fig, "fig_l2_8_3_budget")
