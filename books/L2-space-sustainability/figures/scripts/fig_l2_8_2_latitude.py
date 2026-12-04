#!/usr/bin/env python3
"""Figure 8.2 - fraction of time the EOSAT-1 ground track spends per degree of latitude (i = 97.39 deg) against the fraction of Earth's surface area per degree (analytic; analysis/ch08_demise_screen.out.json for the band fractions)."""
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
d = jload("ch08_demise_screen.out.json")["latitude"]
inc = math.radians(97.39); imax = math.pi - inc
phi = np.linspace(-imax + 1e-4, imax - 1e-4, 4001)
pdf = np.cos(phi) / (math.pi * np.sqrt(np.sin(inc) ** 2 - np.sin(phi) ** 2)) * math.pi / 180
ph2 = np.linspace(-math.pi / 2, math.pi / 2, 400)
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.plot(np.degrees(phi), pdf, color=C["blue"], label="ground-track dwell, i = 97.39 deg")
ax.plot(np.degrees(ph2), np.cos(ph2) / 2 * math.pi / 180, color=C["orange"], ls="--", label="Earth surface area")
ax.set_ylim(0, 0.03); ax.set_xlim(-90, 90)
ax.set_xlabel("Latitude (deg)"); ax.set_ylabel("Fraction per degree")
ax.text(-72, 0.024, f"poleward of 60 deg: {d['time_frac_poleward_60']:.2f} of the time, {d['area_frac_poleward_60']:.2f} of the area\n"
        f"within 30 deg of the equator: {d['time_frac_within_30']:.2f} of the time, {d['area_frac_within_30']:.2f} of the area", fontsize=7.2, va="top")
ax.legend(fontsize=7.5, loc="lower center")
save(fig, "fig_l2_8_2_latitude")
