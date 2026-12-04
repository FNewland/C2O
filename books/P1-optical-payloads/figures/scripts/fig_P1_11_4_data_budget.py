#!/usr/bin/env python3
"""Fig 11.4: daily data budget, generated versus downlinkable (analysis/ch11_data_chain.json; contact numbers from O1)."""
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
d = load("ch11_data_chain.json")["E"]
fig, ax = plt.subplots(figsize=(6.6, 3.6))
cap = d["capacity_bytes"]
names = ["O1 standard day\n(8 × 4 MiB)", "one 4 MiB dump on\nevery ≥ 10° pass", "all 5.6 h of contact\nat HIGH (bound)",
         "one raw frame per\norbit (generated)"]
vals = [cap["standard_day"] / 1e6, cap["every_10deg_pass"] / 1e6, cap["all_contact_at_HIGH"] / 1e6,
        d["generated_per_day_one_frame_per_orbit_bytes"] / 1e6]
cols = [C1, C1, C1, C2]
ax.bar(range(4), vals, color=cols, width=0.6)
ax.axhline(d["raw_frame_bytes"] / 1e6, color=INK, ls="--", lw=1)
ax.text(0.45, d["raw_frame_bytes"] / 1e6 * 1.15, "one raw 2048-line frame (100.66 MB)", fontsize=7)
for i, v in enumerate(vals):
    ax.text(i, v * 1.08, f"{v:.0f} MB", ha="center", fontsize=7.5)
ax.set_yscale("log"); ax.set_ylim(10, 5000)
ax.set_xticks(range(4)); ax.set_xticklabels(names, fontsize=7)
ax.set_ylabel("MB per day"); ax.grid(axis="x", visible=False)
save(fig, "fig_P1_11_4_data_budget")
