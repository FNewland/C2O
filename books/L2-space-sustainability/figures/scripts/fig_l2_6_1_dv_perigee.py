#!/usr/bin/env python3
"""Figure 6.1 - disposal delta-V and residual lifetime against target perigee for EOSAT-1 (analysis/ch06_disposal_trade.out.json)."""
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
d = jload("ch06_disposal_trade.out.json")
t = d["perigee_table"]
hp = [r["hp_km"] for r in t]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.1))
a1.plot(hp, [r["dv_m_s"] for r in t], color=C["blue"])
a1.plot([390], [d["WE6_1"]["dv_m_s"]], "o", color=C["orange"])
a1.annotate(f"390 km: {d['WE6_1']['dv_m_s']} m/s", (390, d["WE6_1"]["dv_m_s"]), (400, 60), fontsize=7.5,
            arrowprops=dict(arrowstyle="-", color=C["grey"], lw=0.7))
a1.axhline(d["WE6_3"]["capability_mean_isp_m_s"], color=C["grey"], ls="--", lw=0.8)
a1.text(505, d["WE6_3"]["capability_mean_isp_m_s"] + 2, "total capability 66.9 m/s", fontsize=7, color=C["grey"])
a1.set_xlabel("Target perigee (km), apogee 513 km"); a1.set_ylabel("Retrograde delta-V (m/s)")
a1.invert_xaxis()
a2.semilogy(hp, [r["life_mean_yr"] for r in t], color=C["blue"], label="mean activity")
a2.semilogy(hp, [r["life_solmin_yr"] for r in t], color=C["orange"], label="solar minimum (x0.35)")
a2.axhline(5, color=C["red"], lw=1.1); a2.text(230, 5.6, "5 yr", color=C["red"], fontsize=7.5)
a2.axvline(390, color=C["grey"], ls=":", lw=0.8); a2.text(388, 0.07, "390 km", fontsize=7, color=C["grey"], ha="right")
p5 = d["WE6_2"]["perigee_for_5yr_solmin_km"]
a2.plot([p5], [5], "o", color=C["orange"], ms=4)
a2.annotate(f"{p5} km", (p5, 5), (440, 1.2), fontsize=7.5, arrowprops=dict(arrowstyle="-", color=C["grey"], lw=0.7))
a2.set_xlabel("Target perigee (km), apogee 513 km"); a2.set_ylabel("Residual lifetime (yr)")
a2.invert_xaxis(); a2.legend(fontsize=7, loc="lower left")
fig.tight_layout()
save(fig, "fig_l2_6_1_dv_perigee")
