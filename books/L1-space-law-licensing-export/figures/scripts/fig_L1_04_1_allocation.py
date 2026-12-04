#!/usr/bin/env python3
"""Figure 4.1 - The allocations around EOSAT-1's two downlinks, typed from RR (2024) Article 5 (primary services in capitals, secondary in lower case).

Volume L1, CC BY 4.0. Drawn from first principles and the sources named in the caption;
nothing is copied from a source figure. Writes figures/out/fig_L1_04_1_allocation.png at 200 dpi.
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
from matplotlib.patches import Rectangle

fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.6, 5.0), gridspec_kw={"height_ratios": [1.15, 1]})
# Panel 1: 2 170-2 520 MHz (same in all three Regions for the bands shown, except 2 300-2 450)
S = [(2170, 2200, ["FIXED", "MOBILE", "MOBILE-SAT.", "(s-E)"]),
     (2200, 2290, ["SPACE OPERATION (s-E)(s-s)", "EARTH EXPLORATION-SAT. (s-E)(s-s)", "FIXED", "MOBILE 5.391",
                   "SPACE RESEARCH (s-E)(s-s)"]),
     (2290, 2300, ["FIXED, MOBILE, SR (deep sp.)"]),
     (2300, 2450, ["FIXED", "MOBILE", "Amateur and radiolocation", "(category differs by Region)"])]
for lo, hi, svc in S:
    hl = lo == 2200
    a1.add_patch(Rectangle((lo, 0), hi - lo, 1, fc=BAND if hl else "white", ec=BLUE if hl else GREY, lw=1.0))
    if hi - lo < 20:
        a1.text((lo + hi) / 2, 0.5, svc[0], ha="center", va="center", fontsize=5.8, color=INK, rotation=90)
        continue
    for j, t in enumerate(svc):
        a1.text((lo + hi) / 2, 0.88 - j * 0.17, t, ha="center", va="top", fontsize=6.0 if hi - lo < 40 else 6.4, color=INK)
a1.axvline(2200.0, color=ORANGE, lw=1.5, ymin=0.0, ymax=1.0)
a1.text(2201.5, 1.04, "EOSAT-1 S-band downlink 2 200.0 MHz", color=ORANGE, fontsize=7)
a1.set_xlim(2170, 2450); a1.set_ylim(0, 1.18); a1.set_yticks([])
a1.spines["left"].set_visible(False)
a1.set_xticks([2170, 2200, 2290, 2450]); a1.tick_params(labelsize=7)
a1.set_xlabel("MHz (2 300-2 450 MHz entries differ by Region; footnotes omitted)", fontsize=7)
# Panel 2: 430-440 MHz, Region 1 vs Region 2
R = {"Region 1": [(430, 432, ["AMATEUR", "RADIOLOCATION"]), (432, 438, ["AMATEUR", "RADIOLOCATION", "Earth expl.-sat. (active)", "5.282"]),
                  (438, 440, ["AMATEUR", "RADIOLOCATION"])],
     "Region 2 (Canada)": [(430, 432, ["RADIOLOCATION", "Amateur"]), (432, 438, ["RADIOLOCATION", "Amateur", "Earth expl.-sat. (active)", "5.282"]),
                           (438, 440, ["RADIOLOCATION", "Amateur"])]}
for k, (reg, rows) in enumerate(R.items()):
    y0 = 1.15 - k * 1.1
    for lo, hi, svc in rows:
        hl = lo == 432
        a2.add_patch(Rectangle((lo, y0 - 1.0), hi - lo, 1.0, fc=BAND2 if hl else "white", ec=ORANGE if hl else GREY, lw=1.0))
        for j, t in enumerate(svc):
            a2.text((lo + hi) / 2, y0 - 0.12 - j * 0.2, t, ha="center", va="top", fontsize=6.2, color=INK)
    a2.text(429.8, y0 - 0.5, reg, ha="right", va="center", fontsize=7)
a2.axvline(437.5, color=ORANGE, lw=1.5)
a2.text(437.6, 1.22, "UHF beacon 437.5 MHz", color=ORANGE, fontsize=7)
a2.axvspan(435, 438, ymin=0, ymax=0.03, color=ORANGE)
a2.text(433.7, -1.12, "435-438 MHz: amateur-satellite on a non-interference basis (No. 5.282)", ha="center", va="center", fontsize=6.4, color=GREY)
a2.set_xlim(427.5, 440); a2.set_ylim(-1.3, 1.35); a2.set_yticks([]); a2.spines["left"].set_visible(False)
a2.set_xticks([430, 432, 435, 438, 440]); a2.tick_params(labelsize=7); a2.set_xlabel("MHz", fontsize=7)
fig.tight_layout()
save(fig, "fig_L1_04_1_allocation")
