#!/usr/bin/env python3
"""Figure 3.2 - Four ways to state EOSAT-1's apogee and perigee from the same element set (data: analysis/ch03_registration.json and ch03_heights.npz).

Volume L1, CC BY 4.0. Drawn from first principles and the sources named in the caption;
nothing is copied from a source figure. Writes figures/out/fig_L1_03_2_altitude_routes.png at 200 dpi.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)

for _f in font_manager.findSystemFonts():
    if "Montserrat" in _f and "Italic" not in _f:
        font_manager.fontManager.addfont(_f)
_fam = "Montserrat" if any("Montserrat" in f.name for f in font_manager.fontManager.ttflist) else "DejaVu Sans"
plt.rcParams.update({"font.family": _fam, "font.size": 9, "axes.edgecolor": "#444444",
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white"})
INK, BLUE, ORANGE, GREEN, PURPLE, GREY, LIGHT, BAND, BAND2 = ("#1f1f1f", "#1f4e79", "#c55a11", "#2e7d32",
                                                              "#6a1b9a", "#6e6e6e", "#bdbdbd", "#e8eef5", "#fdf0e6")


def box(ax, x, y, w, h, text, fc=BAND, ec=BLUE, fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=INK,
            fontweight="bold" if bold else "normal")


def arrow(ax, x1, y1, x2, y2, text=None, fs=7, color=GREY, off=(0.0, 0.0)):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.0, shrinkA=2, shrinkB=2))
    if text:
        ax.text((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], text, fontsize=fs, color=GREY,
                ha="center", va="center", backgroundcolor="white")


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.06, facecolor="white")
    print("wrote", OUT / f"{name}.png")
import numpy as np

d = json.loads((VOL / "analysis" / "ch03_registration.json").read_text(encoding="utf-8"))
z = np.load(VOL / "analysis" / "ch03_heights.npz")
t = z["t_s"] / 60.0
m = t <= 2 * d["nodal_period_J2_min"]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.plot(t[m], z["h_geodetic_km"][m], color=BLUE, lw=1.3, label="osculating height above WGS-84 (route D)")
ax.plot(t[m], z["h_geocentric_km"][m], color=ORANGE, lw=1.1, label="osculating radius minus 6 378.137 km (route C)")
A, Bb = d["route_A_kepler"], d["route_B_brouwer"]
for v, c, lab in ((A["apogee_km"], GREEN, "route A apogee/perigee (Kepler a from mean motion)"),
                  (Bb["apogee_km"], PURPLE, "route B apogee/perigee (SGP4 Brouwer mean a)")):
    ax.axhline(v, color=c, lw=0.9, ls="--", label=lab)
ax.axhline(A["perigee_km"], color=GREEN, lw=0.9, ls="--")
ax.axhline(Bb["perigee_km"], color=PURPLE, lw=0.9, ls="--")
ax.axhline(513.0, color=GREY, lw=0.8, ls=":")
ax.text(t[m][-1], 514, "513 km (configuration altitude)", ha="right", va="bottom", fontsize=6.5, color=GREY)
ax.set_xlabel("time from T-0 (min)"); ax.set_ylabel("height (km)")
ax.set_xlim(0, t[m][-1]); ax.set_ylim(480, 535)
ax.legend(fontsize=6.4, frameon=False, loc="upper left", ncol=1)
save(fig, "fig_L1_03_2_altitude_routes")
