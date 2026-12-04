#!/usr/bin/env python3
"""Figure 6.2 - EOSAT-1 emission-cessation chain (EOL-002) with the verification at each step.

Run: python3 books/L1-space-law-licensing-export/figures/scripts/fig_L1_06_2_shutdown.py
Writes figures/out/fig_L1_06_2_shutdown.png (200 dpi). Volume L1, CC BY 4.0. Drawn from first principles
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
NAME = "fig_L1_06_2_shutdown"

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


fig, ax = plt.subplots(figsize=(7.4, 3.3))
ax.set_xlim(0, 10); ax.set_ylim(0, 4.4); ax.axis("off")
steps = [("Step 2\nTTC_PA_OFF\n(S8, func 67)", "S-band carrier lost\nwithin 10 s; beacon\nshows ttc.pa_on = 0"),
         ("Step 3\nEPS_TRANSPONDER_TX\n(on = 0, func 18)", "No S-band carrier\nfor rest of pass;\nbeacon still heard"),
         ("Step 4\nTTC_BEACON_TX_OFF\n(func 98)", "No beacon packet\nwithin 60 s\n(two periods)"),
         ("Step 5\nListen two passes,\nsend nothing", "No carrier on\nS-band or UHF")]
xs = [1.25, 3.75, 6.25, 8.75]
for x, (a, b) in zip(xs, steps):
    box(ax, x, 3.2, 2.2, 1.05, a, fs=7.5)
    box(ax, x, 1.55, 2.2, 0.95, b, fc="white", ec=GREEN, fs=7)
    arrow(ax, x, 2.66, x, 2.05)
for i in range(3):
    arrow(ax, xs[i] + 1.1, 3.2, xs[i + 1] - 1.1, 3.2)
ax.text(5, 0.45, "RR No. 22.1: cessation of emissions by telecommand.  IARU-CTRL: no re-enable on a power reset;\n"
        "a positive ground command must be needed to transmit again (finding L1-DR-62 for the bootloader beacon).",
        ha="center", fontsize=7, color=GREY)
ax.text(2.5, 4.05, "S-band prime chain: two independent inhibits", ha="center", fontsize=7.5, color=BLUE)
ax.text(7.5, 4.05, "UHF beacon: one telecommand (non-switchable power line)", ha="center", fontsize=7.5, color=ORANGE)
save(fig)
