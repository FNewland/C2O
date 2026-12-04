#!/usr/bin/env python3
"""Figure 8.1 - Multilateral export-control regimes and the national lists that implement them for a Canadian space project.

Run: python3 books/L1-space-law-licensing-export/figures/scripts/fig_L1_08_1_regimes.py
Writes figures/out/fig_L1_08_1_regimes.png (200 dpi). Volume L1, CC BY 4.0. Drawn from first principles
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
NAME = "fig_L1_08_1_regimes"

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


fig, ax = plt.subplots(figsize=(7.4, 4.3))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.4); ax.axis("off")
box(ax, 2.0, 5.6, 3.0, 0.8, "Wassenaar Arrangement\nDual-Use List Cat. 9.A.4;\nMunitions List", fc="white", ec=INK)
box(ax, 5.0, 5.6, 2.4, 0.8, "Missile Technology\nControl Regime\n(Annex)", fc="white", ec=INK)
box(ax, 8.0, 5.6, 2.8, 0.8, "National controls added\nby each State beyond\nthe regime lists", fc="white", ec=INK)
box(ax, 2.0, 3.6, 3.4, 1.4, "Canada: ECL (SOR/89-202)\nGuide, January 2026\nGroup 1: 1-9.A.4 spacecraft\nGroup 5: 5504 strategic, 5505 catch-all\nGroup 6: MTCR items\nGroup 2: munitions", fc=BAND, ec=BLUE, fs=7.5)
box(ax, 7.6, 3.6, 3.6, 1.4, "United States\nITAR: USML Cat. XV (a)-(f)\nEAR: CCL ECCN 9A515 (a.1-a.5,\n.b, .d, .e, .g, .h, .x, .y), 9A004\nde minimis and re-export rules", fc=BAND, ec=BLUE, fs=7.5)
arrow(ax, 2.0, 5.2, 2.0, 4.3); arrow(ax, 5.0, 5.2, 2.6, 4.3); arrow(ax, 2.6, 5.2, 6.6, 4.3, color=LIGHT)
arrow(ax, 5.0, 5.2, 7.2, 4.3, color=LIGHT); arrow(ax, 8.0, 5.2, 8.0, 4.3); arrow(ax, 6.6, 5.4, 3.7, 4.3, color=LIGHT)
box(ax, 2.0, 1.6, 3.4, 1.2, "Permits under EIPA s. 7 (GAC);\nControlled Goods Program\n(DPA Schedule: Group 2,\n5504 parts, US defense articles)", fc="#e8f5e9", ec=GREEN, fs=7.5)
box(ax, 7.6, 1.6, 3.6, 1.2, "DDTC licences and exemptions\n(§126.5 Canadian exemption);\nBIS licences and exceptions\n(STA, LVS)", fc="#e8f5e9", ec=GREEN, fs=7.5)
arrow(ax, 2.0, 2.9, 2.0, 2.2); arrow(ax, 7.6, 2.9, 7.6, 2.2)
arrow(ax, 5.8, 1.6, 3.7, 1.6, "US-origin items in Canada:\nre-export approval; 5504.2.i", off=(0, 0.45))
ax.text(5, 0.35, "Grey arrows: the US lists draw on the same regimes; both States add national controls of their own (top right).",
        ha="center", fontsize=6.5, color=GREY)
save(fig)
