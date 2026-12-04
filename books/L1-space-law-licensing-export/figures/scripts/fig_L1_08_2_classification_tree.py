#!/usr/bin/env python3
"""Figure 8.2 - Classification decision tree for a small Earth-observation spacecraft (US-origin view and Canadian-export view).

Run: python3 books/L1-space-law-licensing-export/figures/scripts/fig_L1_08_2_classification_tree.py
Writes figures/out/fig_L1_08_2_classification_tree.png (200 dpi). Volume L1, CC BY 4.0. Drawn from first principles
and the sources named in the caption; nothing is copied from a source figure.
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
NAME = "fig_L1_08_2_classification_tree"

for _f in font_manager.findSystemFonts():
    if "Montserrat" in _f and "Italic" not in _f:
        font_manager.fontManager.addfont(_f)
_fam = "Montserrat" if any("Montserrat" in f.name for f in font_manager.fontManager.ttflist) else "DejaVu Sans"
plt.rcParams.update({"font.family": _fam, "font.size": 9, "axes.edgecolor": "#444444",
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white"})
INK, BLUE, ORANGE, GREEN, GREY, LIGHT, BAND = ("#1f1f1f", "#1f4e79", "#c55a11", "#2e7d32",
                                               "#6e6e6e", "#bdbdbd", "#e8eef5")


def box(ax, x, y, w, h, text, fc=BAND, ec=BLUE, fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.0))
    t = ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=INK,
                fontweight="bold" if bold else "normal")
    _FIT.append((t, x, y, w, h))


_FIT = []


def _fit_all(fig):
    """Shrink each box's text until it fits inside its box (with a small inner margin)."""
    r = fig.canvas.get_renderer()
    for t, x, y, w, h in _FIT:
        ax = t.axes
        p0 = ax.transData.transform((x - w / 2, y - h / 2)); p1 = ax.transData.transform((x + w / 2, y + h / 2))
        bw, bh = (p1[0] - p0[0]) * 0.94, (p1[1] - p0[1]) * 0.90
        for _ in range(40):
            e = t.get_window_extent(renderer=r)
            if e.width <= bw and e.height <= bh or t.get_fontsize() <= 4.5:
                break
            t.set_fontsize(t.get_fontsize() * 0.95)


def arrow(ax, x1, y1, x2, y2, text=None, fs=7, color=GREY, off=(0.0, 0.0)):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.0, shrinkA=2, shrinkB=2))
    if text:
        ax.text((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], text, fontsize=fs, color=GREY,
                ha="center", va="center", backgroundcolor="white")


def save(fig):
    _fit_all(fig)
    fig.savefig(OUT / f"{NAME}.png", dpi=200, bbox_inches="tight", pad_inches=0.08, facecolor="white")
    print("wrote", OUT / f"{NAME}.png")


fig, ax = plt.subplots(figsize=(7.4, 5.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 8.4); ax.axis("off")
q = dict(fc="white", ec=BLUE, fs=7.2)
ax.text(2.6, 8.15, "If the spacecraft or item is US-origin", ha="center", fontsize=8.5, color=BLUE, fontweight="bold")
ax.text(7.6, 8.15, "Export from Canada", ha="center", fontsize=8.5, color=BLUE, fontweight="bold")
box(ax, 2.6, 7.3, 4.4, 0.85, "Any USML XV(a)(1)-(13) function? EO: VNIR/IR < 40 bands\nand clear aperture > 0.50 m; hyperspectral GSD tests;\nautonomous collision avoidance; PNT signals ...", **q)
box(ax, 0.9, 5.9, 1.6, 0.7, "USML XV(a)\n(ITAR)", fc="#fdecea", ec="#b71c1c", fs=7.5)
box(ax, 3.6, 5.9, 3.6, 0.75, "Remote sensing with aperture\n> 0.35 m and <= 0.50 m, or\nbeyond NIR, or SAR band, or servicing?", **q)
arrow(ax, 1.6, 6.87, 1.0, 6.27, "yes", off=(-0.25, 0)); arrow(ax, 3.2, 6.87, 3.5, 6.3, "no", off=(0.25, 0))
box(ax, 2.0, 4.4, 2.0, 0.75, "9A515.a.1-.a.4\nworldwide licence,\nexcept AU, CA, UK", fc="#fdf0e6", ec=ORANGE, fs=7)
box(ax, 4.45, 4.4, 1.7, 0.75, "9A515.a.5\n(EOSAT-1 if US-origin:\n30 mm, 443-865 nm)", fc="#e8f5e9", ec=GREEN, fs=7)
arrow(ax, 3.0, 5.52, 2.2, 4.8, "yes", off=(-0.25, 0)); arrow(ax, 4.2, 5.52, 4.45, 4.8, "no", off=(0.25, 0))
box(ax, 2.6, 2.9, 4.4, 1.0, "Parts: USML XV(e) thresholds first (optics > 0.50 m,\nFPA peak > 900 nm, mechanical cryocooler, geolocation\n<= 5 m CE90, thrusters > 667.23 N, star tracker <= 1 arcsec);\nelse 9A515.d/.e/.g/.h/.x/.y or another ECCN", **q)
arrow(ax, 2.6, 4.0, 2.6, 3.42)
box(ax, 2.6, 1.3, 4.4, 0.9, "Releases: published or fundamental research\n(EAR Part 734); ITAR public domain. Re-export from\nCanada needs US approval (126.5(d)) or EAR authority", fc=BAND, ec=GREY, fs=7)
arrow(ax, 2.6, 2.4, 2.6, 1.77)
box(ax, 7.6, 7.3, 4.0, 0.85, "Is it a 'spacecraft', 'spacecraft bus', mission\nequipment, on-board C&DH / payload data / AOCS,\nor terrestrial TM/TC or simulator (1-9.A.4.b-f)?", **q)
box(ax, 6.3, 5.75, 1.8, 0.75, "ECL 1-9.A.4\nand 5504.2.a.ii", fc="#fdf0e6", ec=ORANGE, fs=7.5)
box(ax, 8.9, 5.75, 2.0, 0.75, "Other Group 1 items\n(1-3.A, 1-7.A.4, 1-7.A.5 ...)\nor 5504.2.d/.e/.g", **q)
arrow(ax, 6.9, 6.87, 6.4, 6.13, "yes", off=(-0.25, 0)); arrow(ax, 8.3, 6.87, 8.8, 6.13, "no", off=(0.25, 0))
box(ax, 7.6, 4.3, 4.0, 0.85, "Released? General Technology Note (public domain,\nbasic scientific research) or General Software Note\n(public domain); minimum necessary information", **q)
arrow(ax, 6.3, 5.37, 7.0, 4.73); arrow(ax, 8.9, 5.37, 8.2, 4.73)
box(ax, 6.4, 2.85, 1.9, 0.8, "No permit for the\nreleased material", fc="#e8f5e9", ec=GREEN, fs=7)
box(ax, 8.8, 2.85, 2.2, 0.8, "Destination test: US\nexceptions (handbook\nD.5); else permit (s. 7)", fc="#fdf0e6", ec=ORANGE, fs=7)
arrow(ax, 7.0, 3.87, 6.5, 3.25, "yes", off=(-0.25, 0)); arrow(ax, 8.2, 3.87, 8.7, 3.25, "no", off=(0.25, 0))
box(ax, 7.6, 1.3, 4.0, 0.9, "Record: item, entry, reasoning, sources with dates,\nreviewer; advisory opinion from GAC when in doubt;\nCGP registration if a controlled good is held", fc=BAND, ec=GREY, fs=7)
arrow(ax, 7.6, 2.4, 7.6, 1.77)
ax.text(5, 0.25, "A worksheet for engineers. The determination belongs to the exporter's compliance office (and, where needed, to GAC, DDTC or BIS).",
        ha="center", fontsize=6.5, color=GREY)
save(fig)
