#!/usr/bin/env python3
"""Figure 7.3: PA efficiency versus output back-off, with the EOSAT-1 operating points (analysis/ch07_pa_operating_point.json)."""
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
import json
import numpy as np
d = json.load(open(ANA / "ch07_pa_operating_point.json"))
pr = np.array(d["eff_curve_pout_rel"])
obo = -10 * np.log10(pr)
fig, ax = plt.subplots(figsize=(6.2, 3.8))
ax.plot(obo, 100 * np.array(d["eff_curve_A"]), label="Ideal class A (drain)")
ax.plot(obo, 100 * np.array(d["eff_curve_B"]), label="Ideal class B (drain)")
ax.axhline(100, color="#4f8f3a", ls="--", lw=0.8)
ax.text(9.8, 95, "Ideal switching class E/F: 100 % at saturation only", fontsize=7, color="#4f8f3a", ha="right")
ax.axvspan(d["obo_for_acpr30_QPSK_db"] - 0.05, d["obo_for_acpr30_QPSK_db"] + 0.05, color="#888888")
ax.text(d["obo_for_acpr30_QPSK_db"] + 0.15, 66, f"QPSK at ACPR -30 dBc\nOBO {d['obo_for_acpr30_QPSK_db']:.1f} dB", fontsize=7)
ax.plot([0], [100 * d["eosat_eff_final_stage"]], "s", color="#1f4e79")
ax.text(0.15, 100 * d["eosat_eff_final_stage"] + 2, "EOSAT-1 final stage, 25 % (E9 breakdown)", fontsize=7)
ax.plot([0], [100 * d["eosat_eff_total"]], "o", color="#1f4e79")
ax.text(0.15, 100 * d["eosat_eff_total"] - 5, "EOSAT-1 whole TX chain, 2 W / 11 W = 18.2 %", fontsize=7)
ax.plot([0], [100 * d["eff_implied_5W_level"]], "x", color="#c0504d", ms=8)
ax.text(0.15, 100 * d["eff_implied_5W_level"] - 6, "implied by the 5.0 W level on 11 W: 45.5 %", fontsize=7, color="#c0504d")
ax.set_xlim(-0.2, 10); ax.set_ylim(0, 105)
ax.set_xlabel("Output back-off from saturation (dB)")
ax.set_ylabel("Efficiency (%)")
ax.legend(fontsize=7, frameon=False, loc="upper right", bbox_to_anchor=(1.0, 0.88))
save(fig, "fig_s8_07_3_efficiency.png")
