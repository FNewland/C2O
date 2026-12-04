#!/usr/bin/env python3
"""Fig 9.3: Sun-glint radiance at 865 nm across EOSAT-1's swath on the day pass, three seasons, wind 5 m/s (analysis/ch09_glint.json)."""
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
from matplotlib.colors import LogNorm
import ch09_instrument as M
d = load("ch09_glint.json")
fig, axs = plt.subplots(1, 3, figsize=(7.2, 3.6), sharey=True)
for ax, season in zip(axs, ("December solstice", "Equinox", "June solstice")):
    g = d["cases"][f"{season} | W=5"]
    eta = np.array(g["eta_deg"])
    lats = np.array([r["lat"] for r in g["rows"]])
    Z = np.array([[np.nan if v is None else v for v in r["profile_Lg"]] for r in g["rows"]]) / M.LTYP[865]
    Z = np.clip(Z, 1e-3, None)
    pc = ax.pcolormesh(eta, lats, Z, norm=LogNorm(1e-3, 20), cmap="magma_r", shading="auto")
    ax.contour(eta, lats, Z, levels=[0.1], colors=[C1], linewidths=1.0)
    ax.set_title(season, fontsize=8.5)
    ax.set_xlabel("Nadir angle (°)\n(negative = east side)")
    ax.grid(False)
axs[0].set_ylabel("Latitude of sub-satellite point (°)")
cb = fig.colorbar(pc, ax=axs, shrink=0.85, pad=0.02)
cb.set_label("Glint radiance / Ltyp(865)")
save(fig, "fig_P1_09_3_glint")
