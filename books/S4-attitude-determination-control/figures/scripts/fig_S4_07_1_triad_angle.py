#!/usr/bin/env python3
"""Figure 7.1: TRIAD attitude error (1-sigma RSS) against the separation angle of the two vectors, 2 deg noise on each; analytic covariance and Monte Carlo (analysis/ch07_vector_methods.py)."""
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

d = data(7)
fig, ax = plt.subplots(figsize=(7, 3.9))
ax.semilogy(d["triad_th"], d["triad_rss_an"], color=C[0], label="Analytic covariance")
ax.semilogy(d["triad_rss_mc_th"], d["triad_rss_mc"], "o", color=C[1], label="Monte Carlo (4000 draws)")
ax.axvspan(0, 9.8, color="#fdf0e6"); ax.axvspan(170.2, 180, color="#fdf0e6")
ax.text(11, 40, "simulator gate\n|ŝ × B̂| ≤ 0.17", fontsize=8, color=C[1])
ax.set_xlim(0, 180); ax.set_xlabel("Angle between the two vectors (°)")
ax.set_ylabel("Attitude error, 1σ RSS (°)"); ax.legend(loc="upper center")
save(fig, "fig_S4_07_1_triad_angle")
