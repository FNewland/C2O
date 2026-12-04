#!/usr/bin/env python3
"""Figure 7.3 - EOSAT-1 imager geometry: GSD, swath and diffraction limit versus altitude (data: analysis/ch07_rsssa.json).

Run: python3 books/L1-space-law-licensing-export/figures/scripts/fig_L1_07_3_swath_gsd.py
Writes figures/out/fig_L1_07_3_swath_gsd.png (200 dpi). Volume L1, CC BY 4.0. Drawn from first principles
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
NAME = "fig_L1_07_3_swath_gsd"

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


d = json.loads((VOL / "analysis" / "ch07_rsssa.json").read_text())["C7.1"]
import numpy as np
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.1))
hs = [450.0, 513.0, 600.0]
g = [d["geometry"][str(h)]["gsd_m"] for h in hs]
df = [d["geometry"][str(h)]["diffraction_rayleigh_865nm_m"] for h in hs]
ge = [d["geometry"][str(h)]["gsd_edge_across_m"] for h in hs]
a1.plot(hs, g, "o-", color=BLUE, label="nadir GSD (pixel)")
a1.plot(hs, ge, "s--", color=GREEN, label="edge-of-swath GSD, across track")
a1.plot(hs, df, "^-", color=ORANGE, label="Rayleigh limit at 865 nm, D = 30 mm")
for h, v in zip(hs, g):
    a1.annotate(f"{v:.2f} m", (h, v), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=7)
a1.set_xlabel("altitude (km)"); a1.set_ylabel("ground resolution (m)"); a1.set_ylim(0, 50)
a1.legend(fontsize=6.5, frameon=False, loc="lower right"); a1.set_xticks(hs)
sf = [d["geometry"][str(h)]["swath_flat_km"] for h in hs]
ss = [d["geometry"][str(h)]["swath_sph_km"] for h in hs]
a2.bar(np.arange(3) - 0.18, sf, 0.36, color=BLUE, label="flat Earth")
a2.bar(np.arange(3) + 0.18, ss, 0.36, color=GREEN, label="spherical Earth")
for i in range(3):
    a2.text(i + 0.18, ss[i] + 4, f"{ss[i]:.1f}", ha="center", fontsize=7)
    a2.text(i - 0.18, sf[i] + 4, f"{sf[i]:.1f}", ha="center", fontsize=7)
a2.axhline(240, color=GREY, ls=":", lw=1); a2.text(2.45, 243, "courseware 240 km", fontsize=6.5, ha="right", color=GREY)
a2.set_xticks(range(3)); a2.set_xticklabels([f"{h:.0f} km" for h in hs]); a2.set_ylabel("swath (km)")
a2.set_ylim(0, 360); a2.legend(fontsize=6.5, frameon=False, loc="upper left")
fig.tight_layout()
save(fig)
