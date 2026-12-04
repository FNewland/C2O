#!/usr/bin/env python3
"""Figure 7.4 - One day of EOSAT-1 ground track from T-0 with daylit segments and the coarse Canada and USA outlines used in analysis/ch07_rsssa.py.

Run: python3 books/L1-space-law-licensing-export/figures/scripts/fig_L1_07_4_footprint.py
Writes figures/out/fig_L1_07_4_footprint.png (200 dpi). Volume L1, CC BY 4.0. Drawn from first principles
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
NAME = "fig_L1_07_4_footprint"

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


import sys, importlib.util, io, contextlib, numpy as np
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("ch07", VOL / "analysis" / "ch07_rsssa.py")
mod = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(mod)
s = np.load(VOL / "analysis" / "ch07_footprint_samples.npz")
lon, lat, day = s["lon"], s["lat"], s["day"]
fig, ax = plt.subplots(figsize=(7.4, 3.9))
brk = np.where(np.abs(np.diff(lon)) > 180)[0] + 1
for seg_l, seg_b, seg_d in zip(np.split(lon, brk), np.split(lat, brk), np.split(day, brk)):
    ax.plot(seg_l, seg_b, color=LIGHT, lw=0.6)
    m = np.where(seg_d, seg_b, np.nan)
    ax.plot(seg_l, m, color=ORANGE, lw=1.0)
for reg, col, lab in ((mod.CANADA, BLUE, "Canada (coarse)"), (mod.USA, GREEN, "USA (coarse)")):
    for i, poly in enumerate(reg):
        xs = [p[0] for p in poly] + [poly[0][0]]; ys = [p[1] for p in poly] + [poly[0][1]]
        ax.fill(xs, ys, color=col, alpha=0.15, lw=0.8, ec=col, label=lab if i == 0 else None)
ax.plot([], [], color=ORANGE, lw=1.0, label="daylit (solar zenith < 80 deg)")
ax.plot([], [], color=LIGHT, lw=0.6, label="night")
ax.set_xlim(-180, 180); ax.set_ylim(-90, 90); ax.set_xlabel("longitude (deg)"); ax.set_ylabel("latitude (deg)")
ax.set_xticks(range(-180, 181, 60)); ax.set_yticks(range(-90, 91, 30))
ax.legend(fontsize=6.5, loc="lower left", frameon=True, framealpha=0.9)
ax.grid(color="#f0f0f0")
save(fig)
