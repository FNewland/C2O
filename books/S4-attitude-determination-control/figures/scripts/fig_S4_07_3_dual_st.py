#!/usr/bin/env python3
"""Figure 7.3: One-sigma attitude error ellipses (body Y-Z plane) for ST1 alone, ST2 alone and the optimally fused pair, NEA only (analysis/ch07_vector_methods.py)."""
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
fig, axs = plt.subplots(1, 2, figsize=(8.5, 4.0))
th = np.linspace(0, 2 * math.pi, 200)
for (i, j), ax in zip(((1, 2), (0, 2)), axs):
    for P, col, lab in ((d["we73_P1"], C[0], "ST1 (+Z)"), (d["we73_P2"], C[2], "ST2 (45° to +Y)"), (d["we73_Pf"], C[1], "Fused")):
        P = np.array(P)[[i, j]][:, [i, j]] / (math.pi / 180 / 3600) ** 2
        w, V = np.linalg.eigh(P)
        e = V @ np.diag(np.sqrt(w)) @ np.vstack([np.cos(th), np.sin(th)])
        ax.plot(e[0], e[1], color=col, label=lab)
    nm = "XYZ"
    ax.set_xlabel(f"Error about body {nm[i]} (arcsec)"); ax.set_ylabel(f"Error about body {nm[j]} (arcsec)")
    ax.set_aspect("equal"); ax.set_xlim(-45, 45); ax.set_ylim(-45, 45)
axs[0].legend(loc="upper left", fontsize=8)
fig.tight_layout()
save(fig, "fig_S4_07_3_dual_st")
