#!/usr/bin/env python3
"""Figure 3.1 - How registration information for a Canadian satellite reaches the UN Register (Registration Convention Arts II-IV; CPC-2-6-02 s. 8.8; UNOOSA registration resources).

Volume L1, CC BY 4.0. Drawn from first principles and the sources named in the caption;
nothing is copied from a source figure. Writes figures/out/fig_L1_03_1_registration_flow.png at 200 dpi.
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

fig, ax = plt.subplots(figsize=(7.8, 3.9))
ax.set_xlim(0, 12.2); ax.set_ylim(0.75, 6); ax.axis("off")
B = [(1.45, 4.6, "Operator\n(EOSAT-1 Mission)", "orbit, launch, function,\nowner; Parts A-D data"),
     (4.5, 4.6, "Canadian Space\nAgency", "receives the request\n(CPC-2-6-02 s. 8.8)"),
     (7.55, 4.6, "Global Affairs Canada;\nPermanent Mission", "note verbale to the\nSecretary-General"),
     (10.6, 4.6, "UNOOSA:\nUN Register (Art. III)", "ST/SG/SER.E/... document;\nOnline Index entry")]
for x, y, t, sub in B:
    box(ax, x, y, 2.6, 0.95, t, fs=7.2)
    ax.text(x, y - 0.62, sub, ha="center", va="top", fontsize=6.3, color=GREY)
for i in range(3):
    arrow(ax, B[i][0] + 1.3, 4.6, B[i + 1][0] - 1.3, 4.6)
box(ax, 10.6, 1.4, 2.6, 0.85, "Public catalogues\nand researchers", fc="white", ec=GREY, fs=7)
arrow(ax, 10.6, 3.45, 10.6, 1.85, "full and open\naccess (Art. III(2))", off=(0.0, 0))
box(ax, 5.9, 1.4, 4.7, 0.85, "Later updates: change of supervision (Part C),\nend of function, re-entry (Art. IV(3))", fc=BAND2, ec=ORANGE, fs=6.8)
arrow(ax, 4.5, 1.85, 4.5, 3.45)
box(ax, 1.45, 1.4, 2.6, 0.85, "ITU MIFR: separate\nspectrum database", fc="white", ec=PURPLE, fs=6.8)
ax.text(0.15, 5.6, "Only a State, through its Permanent Mission, can register with the Secretary-General;\ndirect submissions by operators or universities are not valid.",
        fontsize=6.6, color=GREY, va="center")
save(fig, "fig_L1_03_1_registration_flow")
