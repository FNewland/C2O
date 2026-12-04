#!/usr/bin/env python3
"""Figure 5.1 - ITU filing flow for a non-GSO network not subject to coordination (RR 2024 numbers).

Run: python3 books/L1-space-law-licensing-export/figures/scripts/fig_L1_05_1_itu_flow.py
Writes figures/out/fig_L1_05_1_itu_flow.png (200 dpi). Volume L1, CC BY 4.0. Drawn from first principles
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
NAME = "fig_L1_05_1_itu_flow"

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


fig, ax = plt.subplots(figsize=(7.2, 4.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 7.2); ax.axis("off")
ax.text(1.6, 6.95, "Operator", ha="center", fontsize=9, fontweight="bold", color=BLUE)
ax.text(5.0, 6.95, "Administration (ISED)", ha="center", fontsize=9, fontweight="bold", color=BLUE)
ax.text(8.4, 6.95, "ITU Radiocommunication Bureau", ha="center", fontsize=9, fontweight="bold", color=BLUE)
for x in (3.3, 6.7):
    ax.plot([x, x], [0.2, 6.8], color=LIGHT, lw=0.8, ls="--")
box(ax, 1.6, 6.1, 2.8, 0.75, "Prepare API data\n(App. 4: orbit, frequencies,\nemissions, PFD, stations)")
box(ax, 5.0, 6.1, 2.8, 0.75, "Check, sign, submit\nby e-Submission (SpaceCap,\nSpaceVal)")
box(ax, 8.4, 6.1, 2.8, 0.75, "Receive API\n(date of receipt starts\nthe No. 11.44 clock)")
arrow(ax, 3.0, 6.1, 3.6, 6.1); arrow(ax, 6.4, 6.1, 7.0, 6.1)
box(ax, 8.4, 4.85, 2.8, 0.75, "Publish in the BR IFIC\n(publication of the API)")
arrow(ax, 8.4, 5.72, 8.4, 5.23)
box(ax, 5.0, 4.85, 2.8, 0.75, "Comments from other\nadministrations (No. 9.3);\nresolve difficulties")
arrow(ax, 7.0, 4.85, 6.4, 4.85)
box(ax, 1.6, 4.85, 2.8, 0.75, "Revise data if needed;\nlicence application\n(CPC-2-6-02) in parallel")
arrow(ax, 3.6, 4.85, 3.0, 4.85)
box(ax, 5.0, 3.45, 2.8, 0.85, "Notification (Art. 11)\nnot earlier than 3 years\nbefore BIU (No. 11.25)")
arrow(ax, 1.6, 4.47, 4.0, 3.75, color=GREY)
box(ax, 8.4, 3.45, 2.8, 0.85, "Examine and record\nin the Master Register\n(MIFR)")
arrow(ax, 6.4, 3.45, 7.0, 3.45)
box(ax, 1.6, 2.05, 2.8, 0.85, "Launch and\nbringing into use (BIU)\nwithin 7 years of API receipt\n(No. 11.44)", fc="#fdf0e6", ec=ORANGE)
box(ax, 5.0, 2.05, 2.8, 0.75, "Confirm BIU to the\nBureau; keep data current")
arrow(ax, 3.0, 2.05, 3.6, 2.05); arrow(ax, 6.4, 2.05, 7.0, 2.05)
box(ax, 8.4, 2.05, 2.8, 0.75, "Recorded assignment\nwith international\nrecognition")
box(ax, 5.0, 0.7, 6.2, 0.65, "Resolution 32 (short-duration missions): API, then notification after launch and no later\nthan two months after BIU; assignments limited to 3 years and 10 satellites", fc="white", ec=GREY, fs=7)
save(fig)
