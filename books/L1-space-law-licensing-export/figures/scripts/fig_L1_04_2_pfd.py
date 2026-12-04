#!/usr/bin/env python3
"""Figure 4.2 - PFD in the worst 4 kHz versus angle of arrival for the three S-band rungs at NOMINAL power, against RR Table 21-4 (data: analysis/ch04_pfd_sweep.npz).

Volume L1, CC BY 4.0. Drawn from first principles and the sources named in the caption;
nothing is copied from a source figure. Writes figures/out/fig_L1_04_2_pfd.png at 200 dpi.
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
fig, ax = plt.subplots(figsize=(7.0, 3.9))
ax.plot(el, z["limit"], color=INK, lw=2.0, label="RR Table 21-4 limit, 2 200-2 300 MHz")
for k, c in (("SAFE", ORANGE), ("LOW", BLUE), ("HIGH", GREEN)):
    w = d["worst_excess"][f"{k}_NOMINAL"]["worst_excess_dB"]
    ax.plot(el, z[k], color=c, lw=1.4, label=f"{k} rung, 2 W, 3 dBi (worst excess {w:+.1f} dB)")
    capped = z[k] - w
    ax.plot(el, capped, color=c, lw=1.0, ls="--")
ax.text(57, -152.5, "dashed: each rung backed off by its own worst excess\n(the three backed-off curves coincide)", fontsize=6.6, color=GREY, ha="center")
ax.set_xlabel("angle of arrival above the horizontal, $\\delta$ (deg)")
ax.set_ylabel("PFD in 4 kHz (dB(W/m²))")
ax.set_xlim(5, 90); ax.set_ylim(-160, -115)
ax.grid(True, color="#eeeeee", lw=0.6)
ax.legend(fontsize=6.6, frameon=False, loc="upper left")
save(fig, "fig_L1_04_2_pfd")
