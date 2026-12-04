#!/usr/bin/env python3
"""Figure 2.1 - Deciding whether a State is a launching State for a space object (Liability Convention Art. I(c); Registration Convention Art. I(a)).

Volume L1, CC BY 4.0. Drawn from first principles and the sources named in the caption;
nothing is copied from a source figure. Writes figures/out/fig_L1_02_1_launching_state.png at 200 dpi.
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

fig, ax = plt.subplots(figsize=(7.4, 4.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 7.2); ax.axis("off")
box(ax, 3.4, 6.7, 4.6, 0.6, "For a given space object and a given State:", fc="white", ec=GREY, fs=8, bold=True)
Q = [(5.6, "Did the State launch it?\n(its agency or a company under its jurisdiction\noperated the launch vehicle)"),
     (4.3, "Did the State procure the launch?\n(it, or an entity attributed to it, bought the launch;\nbrokers and rideshares make this a judgement)"),
     (3.0, "Was it launched from the State's territory?"),
     (1.7, "Was it launched from a facility of the State?\n(e.g. a sea or air launch platform it owns)")]
for i, (y, q) in enumerate(Q):
    box(ax, 3.4, y, 5.4, 0.95, q, fs=7)
    box(ax, 8.4, y, 2.4, 0.6, "Launching State\n(" + ["launches", "procures", "territory", "facility"][i] + ")",
        fc="#dfe9d8", ec=GREEN, fs=7)
    arrow(ax, 6.1, y, 7.2, y, "yes", off=(0, 0.15))
    if i < 3:
        arrow(ax, 3.4, y - 0.48, 3.4, Q[i + 1][0] + 0.48, "no", off=(0.25, 0))
arrow(ax, 3.4, 6.4, 3.4, 6.08)
arrow(ax, 3.4, 1.22, 3.4, 0.75, "no", off=(0.25, 0))
box(ax, 3.4, 0.45, 5.4, 0.55, "Not a launching State for this object: not liable as one\nunder the Liability Convention; cannot be State of registry",
    fc=BAND2, ec=ORANGE, fs=7)
ax.text(7.2, 0.45, "All launching States are jointly and severally\nliable (Art. V); one of them registers\n(Reg. Conv. Art. II(2))",
        fontsize=6.6, color=GREY, va="center")
save(fig, "fig_L1_02_1_launching_state")
