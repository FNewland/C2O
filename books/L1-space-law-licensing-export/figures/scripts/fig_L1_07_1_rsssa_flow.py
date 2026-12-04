#!/usr/bin/env python3
"""Figure 7.1 - RSSSA licensing flow and the review periods of SOR/2007-66 (dates for EOSAT-1 from analysis/ch07_rsssa.json).

Run: python3 books/L1-space-law-licensing-export/figures/scripts/fig_L1_07_1_rsssa_flow.py
Writes figures/out/fig_L1_07_1_rsssa_flow.png (200 dpi). Volume L1, CC BY 4.0. Drawn from first principles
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
NAME = "fig_L1_07_1_rsssa_flow"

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


d = json.loads((VOL / "analysis" / "ch07_rsssa.json").read_text())["C7.3"]
fig, ax = plt.subplots(figsize=(7.4, 4.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.6); ax.axis("off")
box(ax, 1.4, 5.8, 2.4, 0.8, "Preliminary\nconsultation with GAC\n(encouraged)")
box(ax, 4.2, 5.8, 2.6, 0.8, "Application: Schedule 1\nitems 1-32 (full route) or\nmulti-stage route")
box(ax, 7.2, 5.8, 2.8, 0.8, "Interdepartmental review\n(GAC with DND, Public Safety,\nISED, CSA)")
arrow(ax, 2.6, 5.8, 2.9, 5.8); arrow(ax, 5.5, 5.8, 5.8, 5.8)
box(ax, 7.2, 4.4, 2.8, 0.8, "Decision within 180 d of a\ncomplete application (s. 7);\namendments 90 d")
arrow(ax, 7.2, 5.4, 7.2, 4.8)
box(ax, 4.2, 4.4, 2.6, 0.8, "Disposal plan and guarantee\napproved before issue\n(Act s. 9)")
arrow(ax, 5.8, 4.4, 5.5, 4.4)
box(ax, 1.4, 4.4, 2.4, 0.8, "Licence with conditions\n(Act s. 8; Regs s. 12)", fc="#e8f5e9", ec=GREEN)
arrow(ax, 2.9, 4.4, 2.6, 4.4)
ev = [("PDR / CDR reports\nwithin 45 d of each review\n(s. 20)", 1.4), ("Launch contract and\nflight sensor reports\n(s. 21)", 3.6),
      ("Launch report >= 45 d\nbefore launch (s. 22)\nEOSAT-1: " + d["launch_report_by_(s.22, >=45 d before)"], 5.9),
      ("Operational / inoperable\nreport within 21 d (s. 23)", 8.3)]
for t, x in ev:
    box(ax, x, 2.6, 2.1, 0.95, t, fc="white", ec=ORANGE, fs=7)
ax.annotate("", xy=(9.5, 1.65), xytext=(0.3, 1.65), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1))
ax.text(0.3, 1.35, "design reviews", fontsize=7, color=GREY); ax.text(5.9, 1.35, "launch", fontsize=7, color=GREY, ha="center")
ax.text(8.3, 1.35, "operations", fontsize=7, color=GREY, ha="center")
ax.text(5, 0.6, "Throughout operations: incident notice as soon as feasible and written report within 21 d (s. 15);\n"
        "records kept 1 year (s. 16); raw data archived >= 15 months with notice before disposal (s. 17);\n"
        "orders for interruption of service (Act s. 14) and priority access (Act s. 15)", ha="center", fontsize=7, color=GREY)
save(fig)
