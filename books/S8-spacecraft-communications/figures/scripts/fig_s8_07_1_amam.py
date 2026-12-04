#!/usr/bin/env python3
"""Figure 7.1: AM/AM and AM/PM of the illustrative SSPA model (analysis/ch07_pa_operating_point.py)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
OUTDIR = VOL / "figures" / "out"
ANA = VOL / "analysis"
plt.rcParams.update({
    "font.family": ["DejaVu Sans"], "font.size": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e3e3e3", "grid.linewidth": 0.6,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "axes.prop_cycle": matplotlib.cycler(color=["#1f4e79", "#c0504d", "#4f8f3a", "#8064a2", "#d08a1a", "#555555"]),
})
def save(fig, name):
    fig.savefig(OUTDIR / name, dpi=200, bbox_inches="tight")
    print("wrote", OUTDIR / name)
import json, math, sys
import numpy as np
sys.path.insert(0, str(ANA))
import ch07_pa_operating_point as pa
d = json.load(open(ANA / "ch07_pa_operating_point.json"))
pin_db = np.linspace(-20, 6, 300)
a = 10 ** (pin_db / 20)
pout_db = 20 * np.log10(pa.rapp(a))
phi = np.degrees(pa.ampm(a))
fig, ax = plt.subplots(figsize=(6.2, 3.8))
ax.plot(pin_db, pout_db, label="AM/AM (Rapp, p = 2)")
ax.plot(pin_db, pin_db, ls="--", color="#999999", lw=0.8, label="Linear gain")
ax.axhline(0, color="#999999", lw=0.6)
x1, y1 = d["p1db_in_rel_sat_db"], d["p1db_out_rel_psat_db"]
ax.plot([x1], [y1], "o", color="#1f4e79")
ax.annotate(f"P1dB: {y1:.2f} dB below Psat", (x1, y1), xytext=(-17, 1.5), fontsize=7,
            arrowprops=dict(arrowstyle="->", lw=0.7))
ax.set_xlabel("Input power relative to saturation drive (dB)")
ax.set_ylabel("Output power relative to Psat (dB)")
ax.set_ylim(-21, 4)
ax2 = ax.twinx()
ax2.plot(pin_db, phi, color="#c0504d", label="AM/PM")
ax2.set_ylabel("Output phase shift (deg)", color="#c0504d")
ax2.spines["right"].set_visible(True); ax2.grid(False)
ax2.set_ylim(0, 16)
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, fontsize=7, frameon=False, loc="lower right")
save(fig, "fig_s8_07_1_amam.png")
