#!/usr/bin/env python3
"""Figure 6.1 - Decision tree: amateur-satellite, developmental or regular space station licence.

Run: python3 books/L1-space-law-licensing-export/figures/scripts/fig_L1_06_1_route_tree.py
Writes figures/out/fig_L1_06_1_route_tree.png (200 dpi). Volume L1, CC BY 4.0. Drawn from first principles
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
NAME = "fig_L1_06_1_route_tree"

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


fig, ax = plt.subplots(figsize=(7.2, 5.0))
ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis("off")
q = dict(fc="white", ec=BLUE)
box(ax, 5, 7.4, 5.6, 0.75, "Is every link of the mission for self-training, intercommunication\nor technical investigation by licensed amateurs, with no pecuniary interest?\n(RR Nos. 1.56, 1.57)", **q)
box(ax, 2.0, 5.8, 3.4, 0.85, "Telemetry formats published;\nlicensed amateur responsible;\ncommand stations per No. 25.11?", **q)
box(ax, 7.4, 5.8, 3.6, 0.85, "Research, experiment or demonstration;\nno revenue; accepts no protection\nand causes no interference?", **q)
arrow(ax, 3.6, 7.0, 2.4, 6.25, "yes", off=(-0.3, 0.05)); arrow(ax, 6.4, 7.0, 7.0, 6.25, "no", off=(0.3, 0.05))
box(ax, 1.2, 4.0, 2.2, 0.95, "Amateur-satellite\nservice: IARU\ncoordination; API\n(no cost recovery\nfor EA filings)", fc="#e8f5e9", ec=GREEN, fs=6.5)
box(ax, 3.6, 4.0, 2.2, 0.95, "Not amateur: an\nadministration may\ndirect experimental\nuse (written request)", fc="#fdf0e6", ec=ORANGE, fs=6.5)
arrow(ax, 1.6, 5.37, 1.2, 4.5, "yes", off=(-0.3, 0)); arrow(ax, 2.4, 5.37, 3.4, 4.5, "no", off=(0.3, 0))
box(ax, 6.2, 4.0, 2.2, 0.95, "ISED developmental\nlicence (CPC-2-6-02\n§7.4) in a band\nallocated to the\nservice used", fc="#e8f5e9", ec=GREEN, fs=6.5)
box(ax, 8.7, 4.0, 2.2, 0.95, "Regular space\nstation licence\n(CPC-2-6-02)", fc="#e8f5e9", ec=GREEN, fs=6.5)
arrow(ax, 7.0, 5.37, 6.4, 4.5, "yes", off=(-0.3, 0)); arrow(ax, 7.8, 5.37, 8.6, 4.5, "no", off=(0.3, 0))
box(ax, 5, 2.2, 8.8, 1.0, "Every route: ITU filing through the administration (API under No. 9.1 for bands not subject to\ncoordination), compliance with Arts 5, 21 and 22, telecommand shut-down (No. 22.1), debris plan,\nearth-station authorisation, launch-provider RF inhibits (CDS 2.3.7) and the 45-minute rule (CDS 2.4.5)", fc=BAND, ec=GREY, fs=7.5)
for x in (1.2, 3.6, 6.2, 8.7):
    arrow(ax, x, 3.5, x if x in (1.2, 8.7) else x, 2.72)
box(ax, 5, 0.75, 8.8, 0.7, "EOSAT-1's UHF beacon sits on the 'no' branch at the first question: its other links are\nspace operation and EESS, and the mission is Earth observation (Section 6.7)", fc="white", ec=ORANGE, fs=7.5)
save(fig)
