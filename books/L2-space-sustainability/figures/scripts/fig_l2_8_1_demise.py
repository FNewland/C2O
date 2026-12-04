#!/usr/bin/env python3
"""Figure 8.1 - screening demise altitude of solid spheres released at 78 km against diameter, aluminium, stainless steel and titanium (analysis/ch08_demise_screen.out.json)."""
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
d = jload("ch08_demise_screen.out.json")["spheres"]
fig, ax = plt.subplots(figsize=(6.4, 3.3))
cols = {"Al alloy": C["blue"], "stainless steel": C["grey"], "Ti-6Al-4V": C["orange"]}
off = {"Al alloy": 2.0, "stainless steel": -2.0, "Ti-6Al-4V": 0.0}
for mat, rows in d.items():
    xs = [r["d_cm"] for r in rows if r["demised"]]
    ys = [r["alt_km"] for r in rows if r["demised"]]
    ax.plot(xs, ys, "-o", color=cols[mat], ms=3.5, label=mat)
    sx = [r["d_cm"] for r in rows if not r["demised"]]
    ax.plot(sx, [off[mat]] * len(sx), "x", color=cols[mat], ms=6)
ax.axhline(78, color=C["lgrey"], ls="--", lw=0.8); ax.text(29, 79.5, "break-up 78 km", fontsize=7.5, ha="right", color=C["grey"])
ax.text(29, 5, "x = survives to the ground", fontsize=7.5, ha="right", color=C["grey"])
ax.set_xlabel("Sphere diameter (cm)"); ax.set_ylabel("Demise altitude (km)")
ax.set_ylim(-4, 85); ax.set_xlim(0, 31); ax.legend(fontsize=7.5, loc="center left")
save(fig, "fig_l2_8_1_demise")
