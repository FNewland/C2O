#!/usr/bin/env python3
"""Fig 11.3: nesting of an image product in CFDP file-data PDUs and space packets (field lengths as assumed in analysis/ch11_data_chain.py)."""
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
from matplotlib.patches import Rectangle
fig, ax = blank((7.4, 3.3))
def seg(x, y, w, h, t, fc):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=INK, lw=0.8))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=6.8)
seg(0.02, 0.78, 0.96, 0.12, "image product file: header + compressed band cubes + CRC-32 (e.g. 25 MB)", "#e8eef5")
for k in range(4):
    seg(0.02 + k * 0.24, 0.55, 0.23, 0.1, f"segment {k+1} (1000 B)" if k < 3 else "...", "#f4f4f4")
ax.annotate("", xy=(0.135, 0.65), xytext=(0.135, 0.78), arrowprops=dict(arrowstyle="-|>", color=GREY))
seg(0.02, 0.30, 0.06, 0.12, "PH\n6", "#fdf0e6")
seg(0.08, 0.30, 0.10, 0.12, "sec. hdr\n10", "#fdf0e6")
seg(0.18, 0.30, 0.10, 0.12, "CFDP hdr\n4 + 6", "#e9f3ea")
seg(0.28, 0.30, 0.07, 0.12, "offset\n4", "#e9f3ea")
seg(0.35, 0.30, 0.63, 0.12, "file data: 1000 B", "#f4f4f4")
ax.annotate("", xy=(0.66, 0.42), xytext=(0.135, 0.55), arrowprops=dict(arrowstyle="-|>", color=GREY))
ax.text(0.02, 0.22, "space packet = 6-octet primary header + 1024-octet data field (assumed); "
        "CFDP file-data PDU inside the data field", fontsize=6.8, color="#333333")
ax.text(0.02, 0.14, "overhead per packet: 30 octets on 1000 → 3.0 % (computed); TM frames, coding and the "
        "planner's 20 % allowance sit below this (S7, S8)", fontsize=6.8, color="#333333")
save(fig, "fig_P1_11_3_packets")
