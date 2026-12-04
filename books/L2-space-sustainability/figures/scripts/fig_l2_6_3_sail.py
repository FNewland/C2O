#!/usr/bin/env python3
"""Figure 6.3 - natural lifetime from 513 km against drag-sail area (random-tumbling plate, f = 0.5), with the two product classes (analysis/ch06_disposal_trade.out.json)."""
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
d = jload("ch06_disposal_trade.out.json")["WE6_4"]
sw = d["sweep_f0p5"]
S = [r["S_m2"] for r in sw]
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.semilogy(S, [r["life_mean_yr"] for r in sw], color=C["blue"], label="mean activity")
ax.semilogy(S, [r["life_solmin_yr"] for r in sw], color=C["orange"], label="solar minimum")
ax.axhline(5, color=C["red"], lw=1.1); ax.text(4.9, 5.5, "5 yr", color=C["red"], ha="right", fontsize=7.5)
for name, mk_ in (("1.0 m2 / 0.25 kg class", "s"), ("2.2 m2 / 0.285 kg class", "D")):
    Sv = 1.0 if name.startswith("1.0") else 2.2
    for f, col in (("f0.38", C["grey"]), ("f1.0", C["green"])):
        ax.plot([Sv], [d["sails"][name][f]["life_solmin_yr"]], mk_, color=col, ms=5)
ax.plot([], [], "s", color=C["green"], label="product classes, face-on (f = 1.0), solar min.")
ax.plot([], [], "s", color=C["grey"], label="product classes, f = 0.38 calibration, solar min.")
req = d["sail_area_needed_for_5yr_solmin_m2"]["f0.5"]
ax.axvline(req, color=C["grey"], ls=":", lw=0.8); ax.text(req + 0.08, 7.5, f"{req} m$^2$ meets 5 yr\nat solar minimum", fontsize=7)
ax.set_xlabel("Deployed sail area (m$^2$)"); ax.set_ylabel("Lifetime from 513 km (yr)")
ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2)
save(fig, "fig_l2_6_3_sail")
