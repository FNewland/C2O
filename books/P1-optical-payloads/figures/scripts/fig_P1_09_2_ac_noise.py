#!/usr/bin/env python3
"""Fig 9.2: 443 nm water-leaving noise from direct noise and from NIR noise carried by atmospheric correction (analysis/ch09_ocean_colour.py)."""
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
import ch09_instrument as M
d = load("ch09_ocean_colour.json")
side = np.logspace(np.log10(M.GSD_M), 3.05, 200)
n = (side / M.GSD_M) ** 2
lw = 0.10 * M.LTYP[443]
s443, s865 = d["B"]["snr443_full"], d["B"]["snr865_full"]
direct = 100 * M.LTYP[443] / (s443 * np.sqrt(n)) / lw
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.loglog(side, direct, color=C1, lw=1.8, label="direct noise at 443 nm")
for a, ls in (("0.5", "--"), ("1.5", ":")):
    k = d["B"]["cases"][a]["kappa"]
    ac = 100 * k * M.LTYP[865] / (s865 * np.sqrt(n)) / lw
    ax.loglog(side, ac, color=C2, lw=1.4, ls=ls, label=f"from 865 nm via correction, α = {a}")
    ax.loglog(side, np.hypot(direct, ac), color=INK, lw=1.0, ls=ls, label=f"total, α = {a}")
ax.axhline(5, color=GREY, lw=1, ls="-.")
for x, lab in ((100, "100 m"), (300, "300 m"), (1000, "1 km")):
    ax.axvline(x, color="#cccccc", lw=0.8)
    ax.text(x * 1.03, 25, lab, fontsize=7.5, color=GREY)
ax.set_xlabel("Aggregate side (m)")
ax.set_ylabel("1σ noise on $L_w$(443) (%)")
ax.set_xlim(M.GSD_M, 1100); ax.set_ylim(0.05, 40)
ax.legend(fontsize=7.5, loc="lower left")
save(fig, "fig_P1_09_2_ac_noise")
