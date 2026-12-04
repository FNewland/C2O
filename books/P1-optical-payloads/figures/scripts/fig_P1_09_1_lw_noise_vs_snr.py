#!/usr/bin/env python3
"""Fig 9.1: noise on water-leaving radiance versus TOA SNR (data: analysis/ch09_ocean_colour.json)."""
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
snr = np.logspace(1.5, 3.7, 200)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for fw, c in ((0.05, C2), (0.10, C1), (0.15, C3)):
    ax.loglog(snr, 100 / (snr * fw), color=c, lw=1.6, label=f"water-leaving share $f_w$ = {fw:.2f}")
ax.axhline(5, color=GREY, ls="--", lw=1)
ax.text(40, 5.4, "5 % noise target", color=GREY, fontsize=8)
rows = d["B"]["cases"]["0.0"]["rows"]
for name, r in rows.items():
    ax.plot(r["snr443"], r["lw_noise_direct_pct"], "o", color=INK, ms=4)
    ax.annotate(name, (r["snr443"], r["lw_noise_direct_pct"]), textcoords="offset points", xytext=(5, 4), fontsize=7.5)
ax.set_xlabel("TOA signal-to-noise ratio at Ltyp (443 nm)")
ax.set_ylabel("1σ noise on $L_w$(443) (%)")
ax.set_xlim(30, 5000); ax.set_ylim(0.1, 40)
ax.legend(loc="upper right", fontsize=8)
save(fig, "fig_P1_09_1_lw_noise_vs_snr")
