#!/usr/bin/env python3
"""Figure 8.5: Knowledge error of the EOSAT-1 MEKF in COARSE_SUN without a star tracker over one orbit, with the vector update as coded and with the corrected residual patched in memory (analysis/ch08_mekf.py, WE8.5)."""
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

d = data(8)
a = np.array(d["cs_as_coded"]); b = np.array(d["cs_fixed"])
fig, ax = plt.subplots(figsize=(7, 3.9))
t = a[:, 0] / 60
ec = a[:, 2] > 0
ax.fill_between(t, 0.01, 200, where=ec, color="#e8eef5", step="mid", label="Eclipse")
ax.semilogy(t, np.maximum(a[:, 1], 1e-2), color=C[1], lw=1, label="Vector update as coded")
ax.semilogy(t, np.maximum(b[:, 1], 1e-2), color=C[0], lw=1, label="Corrected residual")
ax.set_ylim(0.05, 200); ax.set_xlim(0, t[-1])
ax.set_xlabel("Time from mode entry (min)"); ax.set_ylabel("Knowledge error (°)")
ax.legend(loc="upper left", fontsize=8)
save(fig, "fig_S4_08_5_vector_update")
