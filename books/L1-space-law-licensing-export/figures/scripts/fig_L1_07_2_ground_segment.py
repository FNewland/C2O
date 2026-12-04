#!/usr/bin/env python3
"""Figure 7.2 - EOSAT-1 ground segment and data flows across jurisdictions (stations from orbit.yaml; contact minutes from analysis/ch07_rsssa.json).

Run: python3 books/L1-space-law-licensing-export/figures/scripts/fig_L1_07_2_ground_segment.py
Writes figures/out/fig_L1_07_2_ground_segment.png (200 dpi). Volume L1, CC BY 4.0. Drawn from first principles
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
NAME = "fig_L1_07_2_ground_segment"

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


c = json.loads((VOL / "analysis" / "ch07_rsssa.json").read_text())["C7.5"]["stations"]
fig, ax = plt.subplots(figsize=(7.4, 4.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
box(ax, 5, 6.3, 2.6, 0.7, "EOSAT-1\n(Canadian licensee, Canada registry)", fc="white", ec=INK, bold=True)
st = [("Iqaluit", "Canada", 1.0), ("Inuvik", "Canada", 2.95), ("Svalbard", "Norway (Svalbard)", 4.9),
      ("Troll", "Antarctica, Norwegian\nstation", 6.9), ("O'Higgins", "Antarctica, German\nstation, Chilean base", 8.95)]
for n, j, x in st:
    fc = "#e8f5e9" if j == "Canada" else "#fdf0e6"
    ec = GREEN if j == "Canada" else ORANGE
    box(ax, x, 4.4, 1.8, 1.0, f"{n}\n{j}\n{c[n]['contact_min_per_day']:.0f} min/day", fc=fc, ec=ec, fs=7)
    ax.plot([5, x], [5.95, 4.9], color=LIGHT, lw=0.9)
box(ax, 3.0, 2.4, 3.2, 0.9, "Mission control centre, Ottawa\n(primary control: TC, TM, planning;\ncommand protection plan)", fc=BAND, ec=BLUE, fs=7.5)
box(ax, 7.2, 2.4, 3.2, 0.9, "Archive and processing, Ottawa\n(raw data >= 15 months; Level-1\nproducts CC BY 4.0 within 24 h [E-3])", fc=BAND, ec=BLUE, fs=7.5)
for n, j, x in st:
    arrow(ax, x, 3.88, 3.0 if j == "Canada" else 7.2, 2.88, color=LIGHT)
arrow(ax, 4.6, 2.4, 5.6, 2.4, "TC path", off=(0, 0.25))
box(ax, 7.2, 0.8, 3.2, 0.7, "Public users (open licence)", fc="white", ec=GREY, fs=7.5)
arrow(ax, 7.2, 1.95, 7.2, 1.15)
box(ax, 2.2, 0.8, 3.9, 0.85, "Foreign stations: System Participant\nagreements or licence listing (FAQ 17);\nencrypted links per data protection plan", fc="white", ec=ORANGE, fs=7)
save(fig)
