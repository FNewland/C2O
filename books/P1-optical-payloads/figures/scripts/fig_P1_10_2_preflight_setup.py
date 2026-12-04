#!/usr/bin/env python3
"""Fig 10.2: pre-flight radiometric and spectral calibration set-up (schematic)."""
from pathlib import Path
import json, math, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
ANA = VOL / "analysis"
OUTDIR = VOL / "figures" / "out"
OUTDIR.mkdir(parents=True, exist_ok=True)
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(ANA))
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white",
                     "savefig.facecolor": "white", "axes.grid": True, "grid.color": "#e6e6e6",
                     "grid.linewidth": 0.6, "axes.edgecolor": "#444444", "legend.frameon": False})
INK, C1, C2, C3, C4, GREY = "#1f1f1f", "#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#8a8a8a"
BANDC = {443: "#1f4e79", 560: "#2e7d32", 665: "#c55a11", 865: "#6a1b9a"}
def load(name):
    return json.loads((ANA / name).read_text(encoding="utf-8"))
def save(fig, name):
    fig.savefig(OUTDIR / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUTDIR / f"{name}.png")
d = load("ch09_ocean_colour.json")
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
def box(ax, x, y, w, h, text, fc="#e8eef5", ec="#1f4e79", fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.015", fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK,
            fontweight="bold" if bold else "normal")
def arrow(ax, x0, y0, x1, y1, text=None, fs=7, color="#444444", rad=0.0):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=9, lw=1.0, color=color,
                                 connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 0.02, text, ha="center", va="bottom", fontsize=fs, color="#444444")
def blank(figsize):
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    return fig, ax
from matplotlib.patches import Circle, Rectangle, Polygon
fig, ax = blank((7.2, 3.3))
ax.add_patch(Circle((0.17, 0.55), 0.13, fc="#f4f4f4", ec=INK, lw=1.2))
ax.text(0.17, 0.55, "integrating\nsphere\n(lamps)", ha="center", va="center", fontsize=7.5)
ax.add_patch(Rectangle((0.295, 0.47), 0.03, 0.16, fc="white", ec=INK))
ax.text(0.31, 0.43, "exit port", ha="center", va="top", fontsize=6.8)
ax.add_patch(Rectangle((0.08, 0.15), 0.18, 0.12, fc="#e8eef5", ec=C1))
ax.text(0.17, 0.21, "monochromator\n(spectral scans)", ha="center", va="center", fontsize=7)
arrow(ax, 0.17, 0.27, 0.17, 0.42)
ax.add_patch(Rectangle((0.06, 0.80), 0.22, 0.1, fc="#fdf0e6", ec=C2))
ax.text(0.17, 0.85, "transfer radiometer\n(traceable to NMI)", ha="center", va="center", fontsize=7)
arrow(ax, 0.17, 0.80, 0.17, 0.68)
ax.add_patch(Polygon([[0.45, 0.42], [0.62, 0.47], [0.62, 0.63], [0.45, 0.68]], fc="#eeeeee", ec=INK))
ax.text(0.535, 0.55, "EOSAT-1\nlens", ha="center", va="center", fontsize=7.5)
ax.add_patch(Rectangle((0.64, 0.45), 0.05, 0.2, fc="#d9e2ec", ec=C1))
ax.text(0.665, 0.40, "FPA\n(−15 °C)", ha="center", va="top", fontsize=7)
for yy in (0.50, 0.55, 0.60):
    arrow(ax, 0.33, yy, 0.45, yy, color="#999999")
ax.add_patch(Rectangle((0.40, 0.25), 0.36, 0.55, fc="none", ec=GREY, ls="--"))
ax.text(0.58, 0.82, "thermal-vacuum or purged enclosure", ha="center", fontsize=7, color=GREY)
ax.add_patch(Rectangle((0.80, 0.45), 0.17, 0.2, fc="#e8eef5", ec=C1))
ax.text(0.885, 0.55, "EGSE: DN\nlines, HK,\ntemperatures", ha="center", va="center", fontsize=7)
arrow(ax, 0.69, 0.55, 0.80, 0.55)
ax.text(0.5, 0.06, "Sphere fills the full field and pupil: gain, linearity (lamp steps or dwell steps), flat field. "
        "Monochromator: relative spectral response.", ha="center", fontsize=7, color="#333333")
save(fig, "fig_P1_10_2_preflight_setup")
