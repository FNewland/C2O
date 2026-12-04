#!/usr/bin/env python3
"""Fig 11.2: bits per sample versus near-lossless error limit for four synthetic EOSAT-1 scenes (analysis/ch11_data_chain.json)."""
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
d = load("ch11_data_chain.json")["C"]
fig, ax = plt.subplots(figsize=(6.4, 3.8))
cols = {"open ocean": C1, "ocean front": C3, "coast and land": C2, "broken cloud": C4}
for name, s in d["scenes"].items():
    ms = sorted(int(m) for m in s["near_lossless"])
    H = [s["near_lossless"][str(m)]["H"] for m in ms]
    ax.plot(ms, H, marker="o", color=cols[name], lw=1.4, ms=4, label=name, ls="--" if name == "ocean front" else "-")
ax.axvline(d["read_noise_dn"], color=GREY, ls=":", lw=1)
ax.text(d["read_noise_dn"] + 0.1, 7.6, "read noise\n(2.56 DN)", fontsize=7, color=GREY)
ax2 = ax.secondary_yaxis("right", functions=(lambda b: 12 / np.maximum(b, 0.1), lambda r: 12 / np.maximum(r, 0.1)))
ax2.set_yticks([1.5, 2, 3, 4, 6, 8]); ax2.set_ylabel("compression ratio (12-bit samples)")
ax.set_xlabel("Near-lossless error limit m (DN, maximum absolute error)")
ax.set_ylabel("Entropy of coded residual (bits/sample)")
ax.set_ylim(1, 8.5); ax.set_xlim(-0.3, 8.5)
ax.legend(fontsize=8)
save(fig, "fig_P1_11_2_rate_distortion")
