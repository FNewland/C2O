#!/usr/bin/env python3
"""Figure 4.3 - Effect of the antenna pattern on the SAFE-rung PFD: ideal nadir-pointed cos^n patterns with the directivity 2(n+1) each implies (data: analysis/ch04_pfd_sweep.npz).

Volume L1, CC BY 4.0. Drawn from first principles and the sources named in the caption;
nothing is copied from a source figure. Writes figures/out/fig_L1_04_3_pfd_pattern.png at 200 dpi.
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

z = np.load(VOL / "analysis" / "ch04_pfd_sweep.npz")
d = json.loads((VOL / "analysis" / "ch04_radio.json").read_text(encoding="utf-8"))
el = z["el"]
fig, ax = plt.subplots(figsize=(7.0, 3.7))
ax.plot(el, z["limit"], color=INK, lw=2.0, label="RR Table 21-4 limit")
for n, c, ls in ((0, ORANGE, "-"), (1, BLUE, "--"), (2, GREEN, ":")):
    ps = d["pattern_sensitivity"][f"n{n}"]
    ax.plot(el, z[f"SAFE_n{n}"], color=c, lw=1.5, ls=ls,
            label=f"n = {n}: {ps['boresight_gain_dBi']:.1f} dBi at nadir, {ps['gain_at_5deg_el_dBi']:.1f} dBi at $\\delta$ = 5° "
                  f"(worst excess {ps['rungs']['SAFE']['worst_excess_dB']:+.1f} dB)")
ax.set_xlabel("angle of arrival above the horizontal, $\\delta$ (deg)")
ax.set_ylabel("SAFE-rung PFD in 4 kHz (dB(W/m²))")
ax.set_xlim(5, 90); ax.set_ylim(-158, -110)
ax.grid(True, color="#eeeeee", lw=0.6)
ax.legend(fontsize=6.4, frameon=False, loc="lower right")
save(fig, "fig_L1_04_3_pfd_pattern")
