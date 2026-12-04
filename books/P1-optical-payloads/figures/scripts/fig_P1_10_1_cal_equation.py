#!/usr/bin/env python3
"""Fig 10.1: the radiometric calibration equation as a processing flow, DN to radiance, with the source of each term."""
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
fig, ax = blank((7.4, 2.9))
y = 0.58; h = 0.24; w = 0.145
steps = ["Raw DN\n$DN(b,i,l)$", "Subtract dark\n$DN - D(b,i,T)$", "Linearity\n$f^{-1}(\\cdot)$",
         "Flat field\n$\\div\\,g(b,i)$", "Absolute gain\n$\\div\\,K(b)\\,t$"]
xs = [0.0 + k * 0.168 for k in range(6)]
for t, x in zip(steps, xs):
    box(ax, x, y, w, h, t, fs=7.2)
box(ax, xs[5], y, w, h, "TOA radiance\n$L(b,i,l)$", fc="#fdf0e6", ec="#c55a11", fs=7.2)
for k in range(5):
    arrow(ax, xs[k] + w, y + h / 2, xs[k + 1], y + h / 2)
src = ["shutter-closed\ndark lines\n(on board,\neach campaign)", "photon transfer,\nmulti-dwell sets\n(pre-flight)",
       "sphere pre-flight;\nlamp trends\nin flight", "sphere pre-flight;\nlunar trend;\nvicarious update"]
for t, x in zip(src, xs[1:5]):
    ax.text(x + w / 2, y - 0.04, t, ha="center", va="top", fontsize=6.4, color="#555555")
ax.text(0.0, 0.03, "Each coefficient carries its own uncertainty and its own temperature and time dependence; "
        "Section 10.6 adds them.", fontsize=7, color="#333333")
save(fig, "fig_P1_10_1_cal_equation")
