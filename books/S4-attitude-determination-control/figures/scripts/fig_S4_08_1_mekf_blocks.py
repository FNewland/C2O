#!/usr/bin/env python3
"""Figure 8.1: Block diagram of the EOSAT-1 MEKF (aocs_estimator.MEKF6) with its sensor paths as wired in aocs_basic._tick_estimator."""
import json
import math
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
OUTDIR = VOL / "figures" / "out"
ANA = VOL / "analysis"
sys.path.insert(0, str(ANA))
for _f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]
mpl.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 10, "axes.labelsize": 10, "axes.edgecolor": "#1f1f1f",
    "axes.prop_cycle": mpl.cycler(color=C), "axes.grid": True,
    "grid.color": "#bdbdbd", "grid.linewidth": 0.5, "grid.alpha": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "legend.fontsize": 9,
    "figure.facecolor": "white", "savefig.facecolor": "white",
    "savefig.dpi": 200, "lines.linewidth": 1.8,
})


def data(ch):
    p = ANA / "out" / f"ch{ch:02d}.json"
    if not p.exists():
        raise SystemExit(f"run analysis/ch{ch:02d}_*.py --json {p} first")
    return json.loads(p.read_text())


def save(fig, name):
    out = OUTDIR / f"{name}.png"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.12, dpi=200)
    plt.close(fig)
    print("wrote", out.name)

from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(9.5, 4.6)); ax.axis("off"); ax.set_xlim(0, 19); ax.set_ylim(0, 9)
def box(x, y, w, hh, t, col="#e8eef5"):
    ax.add_patch(FancyBboxPatch((x, y), w, hh, boxstyle="round,pad=0.05", fc=col, ec="#1f1f1f", lw=1))
    ax.text(x + w / 2, y + hh / 2, t, ha="center", va="center", fontsize=7.5)
def arr(x0, y0, x1, y1):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="->", lw=1))
box(0.2, 6.6, 3.0, 1.4, "Gyros (3 axes)\nω̃ = ω + b + noise", "#fdf0e6")
box(0.2, 3.9, 3.0, 1.6, "Star tracker ST1/ST2\nquaternion, 1 Hz\n(4 fixes/tick in FINE)", "#fdf0e6")
box(0.2, 1.0, 3.0, 1.8, "CSS sun vector\n+ magnetometer\n(no tracker aiding)", "#fdf0e6")
box(4.4, 6.6, 3.6, 1.4, "Propagate\nq ← q ⊗ exp(½(ω̃ − b̂)h)\nP ← ΦPΦᵀ + Q")
box(4.4, 3.9, 3.6, 1.6, "Innovation 2 δq₁:₃\nMahalanobis gate\nd² > 27 → reject")
box(4.4, 1.0, 3.6, 1.8, "TRIAD snap if far\n(|s×B| > 0.17)\nelse vector updates σ 2°")
box(9.3, 3.9, 3.4, 1.6, "Kalman gain\nJoseph update\nδx = K ν")
box(13.8, 3.9, 2.8, 1.6, "Reset\nq ← q ⊗ δq(δθ)\nb ← b + δb")
box(13.8, 6.6, 4.8, 1.4, "Outputs: q̂, ω̂ = ω̃ − b̂\nknowledge 3σ = 3√(trace of attitude block of P) (0x02A7)")
arr(3.2, 7.3, 4.4, 7.3); arr(3.2, 4.7, 4.4, 4.7); arr(3.2, 1.9, 4.4, 1.9)
arr(8.0, 4.7, 9.3, 4.7); arr(8.0, 1.9, 9.3, 4.3); arr(12.7, 4.7, 13.8, 4.7)
arr(15.2, 5.5, 15.2, 6.6); arr(8.0, 7.3, 13.8, 7.3)
ax.annotate("", (6.2, 5.5), (6.2, 6.6), arrowprops=dict(arrowstyle="->", lw=1, color="#6e6e6e"))
ax.text(6.35, 6.0, "prediction", fontsize=7, color="#6e6e6e")
ax.text(11.0, 3.3, "the next propagation starts from the reset q̂, b̂", fontsize=7, color="#6e6e6e", ha="center")
save(fig, "fig_S4_08_1_mekf_blocks")
