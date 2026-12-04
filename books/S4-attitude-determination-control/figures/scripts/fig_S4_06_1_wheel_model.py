#!/usr/bin/env python3
"""Figure 6.1: Block diagram of the reaction-wheel model used by the EOSAT-1 simulator (aocs_basic._apply_wheel_torque)."""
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
fig, ax = plt.subplots(figsize=(9.5, 3.4)); ax.axis("off"); ax.set_xlim(0, 18.8); ax.set_ylim(0, 5.6)
def box(x, y, w, hh, t, col="#e8eef5"):
    ax.add_patch(FancyBboxPatch((x, y), w, hh, boxstyle="round,pad=0.05", fc=col, ec="#1f1f1f", lw=1))
    ax.text(x + w / 2, y + hh / 2, t, ha="center", va="center", fontsize=7.5)
W, G = 2.7, 0.44
xs = [0.1 + k * (W + G) for k in range(6)]
labels = ["Body torque\ncommand $\\tau_c$", "Allocation\n$\\dot h_c=-A^{+}\\tau_c$\n+ null-space bias",
          "Clamp\n$|\\dot h_c|\\leq$ 2 mN m\n(direction kept)", "Motor lag\n0.05 s\n+ friction comp.",
          "Wheel\n$\\dot h=\\tau_m-\\tau_f$\n$|h|\\leq$ 30 mN m s", "Body reaction\n$-A\\,\\dot h$"]
for x, t in zip(xs, labels):
    box(x, 2.8, W, 1.5, t)
for k in range(5):
    ax.annotate("", (xs[k + 1], 3.55), (xs[k] + W, 3.55), arrowprops=dict(arrowstyle="->", lw=1))
box(xs[4], 0.3, W, 1.3, "Bearing friction\n$c\\,(1+10d)+v|\\omega|$", "#fdf0e6")
ax.annotate("", (xs[4] + W / 2, 2.8), (xs[4] + W / 2, 1.6), arrowprops=dict(arrowstyle="->", lw=1))
ax.text(xs[4] + W / 2 + 0.15, 2.1, "$\\tau_f$", fontsize=9)
ax.text(9.2, 5.1, "Only the nominal friction is compensated; the excess of a degraded bearing (d > 0) torques the body.", ha="center", fontsize=8, style="italic", color="#6e6e6e")
save(fig, "fig_S4_06_1_wheel_model")
