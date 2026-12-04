#!/usr/bin/env python3
"""Fig 10.3: EOSAT-1 calibration state machine as implemented in the simulator's payload_basic.py (modes 0/1/2, 15 s per phase, abort reasons 1-5)."""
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
fig, ax = blank((7.2, 3.8))
box(ax, 0.02, 0.62, 0.16, 0.16, "IDLE (0)\npayload STANDBY", fs=7.5)
box(ax, 0.27, 0.78, 0.26, 0.15, "DARK_FRAME (1)\nshutter CLOSED, lamp OFF\n15 s, ~10 frames", fs=7)
box(ax, 0.27, 0.40, 0.26, 0.15, "FLAT_FIELD (2)\nshutter OPEN, lamp ON\n15 s, ~10 frames", fs=7)
box(ax, 0.66, 0.60, 0.17, 0.16, "COMPLETE (3)\nbias / gain stored;\ncal_valid_mask", fs=7, fc="#e9f3ea", ec=C3)
box(ax, 0.66, 0.10, 0.2, 0.16, "ABORTED\nproducts discarded;\ncal_abort_reason 1-5", fs=7, fc="#fdf0e6", ec=C2)
arrow(ax, 0.18, 0.74, 0.27, 0.85, rad=-0.1)
ax.text(0.13, 0.86, "mode 0 or 2", fontsize=7, color="#444444")
arrow(ax, 0.18, 0.66, 0.27, 0.47, rad=0.1)
ax.text(0.15, 0.53, "mode 1", fontsize=7, color="#444444")
arrow(ax, 0.40, 0.78, 0.40, 0.55)
ax.text(0.415, 0.665, "mode 2: sequencer opens\nshutter, lights lamp", fontsize=6.6, color="#444444", va="center")
arrow(ax, 0.53, 0.86, 0.66, 0.72, rad=-0.1)
ax.text(0.56, 0.88, "mode 0 done", fontsize=7, color="#444444")
arrow(ax, 0.53, 0.47, 0.66, 0.64, "done", rad=0.1)
arrow(ax, 0.48, 0.40, 0.70, 0.26, rad=0.15)
arrow(ax, 0.50, 0.80, 0.78, 0.26, rad=-0.25)
ax.text(0.86, 0.43, "abort if: detector\nunpowered (1), shutter\nmoved (2), lamp changed\n(3), FPA left band (4),\noperator (5)",
        fontsize=6.5, color=C2, va="center")
ax.text(0.02, 0.33, "Start refused unless:\n• payload not OFF, not IMAGING\n• fpa_ready = 1\n• dark: shutter closed,\n  lamp off\n• flat: lamp powered\n  (mode 1: shutter open, lamp on)",
        fontsize=6.6, color="#333333", va="center")
save(fig, "fig_P1_10_3_cal_state_machine")
