#!/usr/bin/env python3
"""Figure 5.2 - EOSAT-1 ITU, ISED and RSSSA calendar counted back from T-0 (data: analysis/ch05_filing.json).

Run: python3 books/L1-space-law-licensing-export/figures/scripts/fig_L1_05_2_calendar.py
Writes figures/out/fig_L1_05_2_calendar.png (200 dpi). Volume L1, CC BY 4.0. Drawn from first principles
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
NAME = "fig_L1_05_2_calendar"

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
d = json.loads((VOL / "analysis" / "ch05_filing.json").read_text())["C5.4"]
D = lambda s: dt.date.fromisoformat(s)
rows = [
    ("API window (RR 9.1)", D(d["API_earliest_RR9.1"]), D(d["API_preferably_by_RR9.1"]), BLUE, "earliest 7 yr / preferably 2 yr before BIU"),
    ("Notification window (RR 11.25)", D(d["notification_earliest_RR11.25"]), D(d["T0"]), BLUE, "not earlier than 3 yr before BIU"),
    ("ITU filing via ISED, same campaign", D(d["ITU_filing_via_ISED_not_before"]), D(d["ISED_application_by_CPC"]), GREEN, "filing <= 6 months before application"),
    ("ISED processing (126 d standard)", D(d["ISED_application_by_CPC"]), D(d["ISED_licence_operational_by_N2"]), GREEN, ""),
    ("ISED licence operational (N2, 60 d)", D(d["ISED_licence_operational_by_N2"]), D(d["T0"]), GREEN, ""),
    ("RSSSA decision period (180 d)", D(d["RSSSA_complete_application_by"]), D(d["ISED_licence_operational_by_N2"]), ORANGE, ""),
    ("RSSSA launch report (s. 22, 45 d)", D(d["RSSSA_launch_report_by_(s.22, 45 d)"]), D(d["T0"]), ORANGE, ""),
]
fig, ax = plt.subplots(figsize=(7.4, 3.6))
for i, (lab, a, b, c, note) in enumerate(rows[::-1]):
    ax.barh(i, (b - a).days, left=mdates.date2num(a), height=0.5, color=c, alpha=0.85)
    if lab.startswith(("ISED", "RSSSA", "ITU")):
        ax.text(mdates.date2num(a) - 25, i, "from " + a.isoformat(), va="center", ha="right", fontsize=6.5, color=GREY)
    else:
        ax.text(mdates.date2num(b) - 25, i, note, va="center", ha="right", fontsize=6.5, color="white")
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=7.5)
t0 = mdates.date2num(D(d["T0"]))
ax.axvline(t0, color=INK, lw=1); ax.text(t0, len(rows) - 0.3, " T-0 = BIU\n 2026-08-20", fontsize=7, va="bottom")
ax.xaxis_date(); ax.xaxis.set_major_locator(mdates.YearLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.set_xlim(mdates.date2num(dt.date(2019, 1, 1)), mdates.date2num(dt.date(2028, 6, 1)))
ax.grid(axis="x", color="#eeeeee"); ax.set_axisbelow(True)
save(fig)
