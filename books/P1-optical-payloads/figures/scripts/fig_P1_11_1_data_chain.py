#!/usr/bin/env python3
"""Fig 11.1: EOSAT-1 payload data chain from focal plane to ground (rates from analysis/ch11_data_chain.json)."""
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
d = load("ch11_data_chain.json")["A"]
fig, ax = blank((7.4, 3.2))
w, h, y = 0.135, 0.22, 0.6
labels = ["Focal plane\n4 × 8192 px\n244 lines/s", "ADC, format\n12 bit\n%.1f Mbit/s" % d["raw_rate_cfg_mbps"],
          "SpaceWire\n≥ %.0f Mbit/s\nline rate" % d["spw_line_rate_needed_mbps_packed"], "Compressor\nCCSDS 123\n(121, 122 option)",
          "Mass memory\n20 000 MB\n8 segments", "Packetiser\nspace packets\n+ CFDP PDUs", "S-band HIGH\n128 kbit/s\n(≥ 10° passes)"]
xs = [k * 0.144 for k in range(7)]
for t, x in zip(labels, xs):
    box(ax, x, y, w, h, t, fs=6.2)
for k in range(6):
    arrow(ax, xs[k] + w, y + h / 2, xs[k + 1], y + h / 2)
ax.text(0.5, 0.42, "the rate falls by a factor of %.0f between the focal plane (%.1f Mbit/s) and the HIGH rung (0.128 Mbit/s)" % (d["raw_rate_cfg_mbps"] / 0.128, d["raw_rate_cfg_mbps"]),
        ha="center", fontsize=7.2, color="#333333")
ax.annotate("", xy=(0.98, 0.36), xytext=(0.02, 0.36), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.0))
ax.text(0.07, 0.2, "on board, during the 8.4 s strip", fontsize=7, color=GREY)
ax.text(0.62, 0.2, "between passes and during contact", fontsize=7, color=GREY)
save(fig, "fig_P1_11_1_data_chain")
