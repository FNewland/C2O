#!/usr/bin/env python3
"""Fig 9.4: SNR at Ltyp versus product resolution, per band, with IOCCG-13 targets (analysis/ch09_ocean_colour.py)."""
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
side = np.logspace(np.log10(M.GSD_M), np.log10(1500), 200)
fig, ax = plt.subplots(figsize=(6.4, 3.9))
for b in M.BANDS:
    s1 = M.snr_at(M.LTYP[b], b)
    ax.loglog(side, s1 * side / M.GSD_M, color=BANDC[b], lw=1.6, label=f"{b} nm")
    ax.plot(1000, M.SNR_SPEC_1KM[b], marker="s" if b != 865 else "D", color=BANDC[b], ms=6, mfc="white", mew=1.4)
ax.text(1060, 1040, "IOCCG-13 SNR-spec\n(1000; 600 at 865 nm)", fontsize=7.5, color=GREY, va="bottom")
for x, lab in ((300, "coastal target\n~300 m"), (1000, "open-ocean\ntarget 1 km"), (120, "HawkEye\nGSD ~120 m")):
    ax.axvline(x, color="#bbbbbb", lw=0.9, ls="--")
    ax.text(x * 0.96, 18, lab, fontsize=7, color=GREY, ha="right", va="bottom")
ax.set_xlabel("Product resolution (aggregate side, m)")
ax.set_ylabel("SNR at Ltyp")
ax.set_xlim(M.GSD_M, 1500); ax.set_ylim(15, 6000)
ax.legend(fontsize=8, loc="upper left")
save(fig, "fig_P1_09_4_resolution_snr")
