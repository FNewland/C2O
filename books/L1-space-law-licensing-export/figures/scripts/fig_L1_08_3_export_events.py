#!/usr/bin/env python3
"""Figure 8.3 - Export events on the EOSAT-1 launch-campaign timeline (dates assumed relative to T-0; data: analysis/ch08_export.json).

Run: python3 books/L1-space-law-licensing-export/figures/scripts/fig_L1_08_3_export_events.py
Writes figures/out/fig_L1_08_3_export_events.png (200 dpi). Volume L1, CC BY 4.0. Drawn from first principles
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
NAME = "fig_L1_08_3_export_events"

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


import datetime as dt
import matplotlib.dates as mdates
ev = json.loads((VOL / "analysis" / "ch08_export.json").read_text())["C8.6"]["events"]
kind = ["technical data (intangible)", "technical data (intangible)", "hardware (temporary export, EM)",
        "hardware (permanent export, FM)", "services and technical data at site", "", "technical data (inbound)"]
fig, ax = plt.subplots(figsize=(7.4, 3.4))
ax.axhline(0, color=INK, lw=1)
for i, (e, k) in enumerate(zip(ev, kind)):
    x = mdates.date2num(dt.date.fromisoformat(e["date"]))
    y, dx = [(0.8, 0), (-0.8, 0), (0.8, 0), (-0.6, -70), (1.25, -60), (-1.25, 25), (0.55, 70)][i]
    ax.plot([x, x + dx], [0, y], color=LIGHT, lw=0.8)
    ax.plot(x, 0, "o", color=ORANGE if e["days"] == 0 else BLUE, ms=5)
    lab = e["event"] if len(e["event"]) < 46 else e["event"][:44].rsplit(" ", 1)[0] + "\n" + e["event"][44:].lstrip() if False else e["event"]
    import textwrap
    ax.text(x + dx, y + (0.06 if y > 0 else -0.06), "\n".join(textwrap.wrap(lab, 30)) + (f"\n[{k}]" if k else "") + f"\n{e['date']}",
            ha="center", va="bottom" if y > 0 else "top", fontsize=6.2)
ax.set_ylim(-1.9, 1.9); ax.set_yticks([])
ax.xaxis_date(); ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2)); ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
ax.spines["left"].set_visible(False)
ax.set_xlim(mdates.date2num(dt.date(2025, 7, 1)), mdates.date2num(dt.date(2026, 11, 30)))
plt.setp(ax.get_xticklabels(), fontsize=7)
save(fig)
