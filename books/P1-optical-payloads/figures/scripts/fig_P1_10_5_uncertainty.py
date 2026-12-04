#!/usr/bin/env python3
"""Fig 10.5: pre-flight absolute calibration uncertainty budget (assumed components, RSS) and the vicarious match-ups needed (analysis/ch10_calibration.json)."""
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
d = load("ch10_calibration.json")["G"]
items = list(d["preflight"].items())
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.4), gridspec_kw={"width_ratios": [1.6, 1]})
names = [k for k, _ in items][::-1] + ["RSS total"]
vals = [v for _, v in items][::-1] + [d["rss"]]
cols = [C1] * len(items) + [INK]
ax.barh(range(len(vals)), vals, color=cols, height=0.6)
ax.axvline(d["target_preflight"], color=C2, ls="--", lw=1)
ax.text(d["target_preflight"] + 0.03, len(vals) - 1.3, "2 % target", color=C2, fontsize=7)
ax.set_yticks(range(len(vals))); ax.set_yticklabels(names, fontsize=6.8)
ax.set_xlabel("1σ uncertainty (%)"); ax.grid(axis="y", visible=False)
for i, v in enumerate(vals):
    ax.text(v + 0.03, i, f"{v:.2f}" if i == len(vals) - 1 else f"{v:.1f}", va="center", fontsize=6.8)
ax.set_xlim(0, 2.5)
n = np.arange(1, 201)
for s, c in (("3.0", C3), ("5.0", C4)):
    ax2.plot(n, float(s) / np.sqrt(n), color=c, lw=1.5, label=f"{s} % per match-up")
ax2.axhline(0.5, color=C2, ls="--", lw=1)
ax2.text(120, 0.53, "0.5 % goal", color=C2, fontsize=7)
ax2.set_xlabel("Number of match-ups"); ax2.set_ylabel("Gain uncertainty (%)")
ax2.set_ylim(0, 3); ax2.legend(fontsize=7)
fig.tight_layout()
save(fig, "fig_P1_10_5_uncertainty")
