#!/usr/bin/env python3
"""Figure 5.3 - EOSAT-1 lifetime from end of mission against the solar-cycle phase at end of mission, two density models (analysis/ch05_lifetime_compliance.out.json)."""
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
d = jload("ch05_lifetime_compliance.out.json")
e, s = d["ensemble_yr"], d["summary"]
ph = list(range(11))
fig, ax = plt.subplots(figsize=(6.6, 3.4))
for case, col in (("natural", C["blue"]), ("disposal", C["orange"])):
    lab = "natural decay from 513 km" if case == "natural" else "513 x 390 km disposal orbit"
    ax.plot(ph, e[case]["A_B1.0"], "-o", color=col, ms=3.5, label=f"{lab}, model A (CIRA-72 scaled)")
    ax.plot(ph, e[case]["B_B1.0"], "--s", color=col, ms=3.5, label=f"{lab}, model B (NRLMSIS 2.1 mean)")
    ax.axhline(s[case]["core_p50_yr"], color=col, lw=0.8, ls=":")
    ax.text(10.3, s[case]["core_p50_yr"], f"p50 {s[case]['core_p50_yr']:.2f}", va="center", fontsize=7.5, color=col)
ax.axhline(5.0, color=C["red"], lw=1.2)
ax.text(2.3, 5.15, "5-year limit", color=C["red"], fontsize=8)
ax.set_xlabel("End of mission, years after solar minimum (F10.7 = 70 at 0, 200 at 5.5)")
ax.set_ylabel("Lifetime from end of mission (yr)")
ax.set_xlim(-0.3, 11.6); ax.set_ylim(0, 9)
ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
save(fig, "fig_l2_5_3_epoch_sweep")
