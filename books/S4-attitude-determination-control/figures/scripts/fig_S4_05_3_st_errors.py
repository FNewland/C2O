#!/usr/bin/env python3
"""Figure 5.3: Star-tracker error terms of the simulator model (NEA, low-frequency thermo-elastic error, mounting misalignment) over two orbits, cross-boresight X axis of ST1."""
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

import ch05_env as E
sc = E.AOCS["sensors"]["star_tracker"]
rng = np.random.default_rng(54)
n = int(2 * E.PERIOD)
tau, sig = 5670.0, sc["lf_bias_arcsec"]
lf = np.zeros(n); x = 0.0
for k in range(n):
    x += -x / tau + rng.normal(0, sig) * math.sqrt(2 / tau)
    lf[k] = x
nea = rng.normal(0, sc["nea_cross_arcsec"], n)
mis = sc["misalign_arcsec"] * 1.0          # x component of 15*(1,-0.7,0.4)
t = np.arange(n) / 60
fig, ax = plt.subplots(figsize=(7, 3.8))
ax.plot(t, mis + lf + nea, color=C[6], lw=0.4, alpha=0.6, label="Total (1 Hz fixes)")
ax.plot(t, mis + lf, color=C[0], lw=1.8, label="Misalignment + LF error")
ax.axhline(mis, color=C[1], lw=1.2, ls="--", label="Misalignment (static)")
ax.set_xlabel("Time (min)"); ax.set_ylabel("ST1 error about body X (arcsec)")
ax.legend(loc="upper right", fontsize=8)
save(fig, "fig_S4_05_3_st_errors")
