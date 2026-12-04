#!/usr/bin/env python3
"""Fig. 6.4 -- cycles to 80 % capacity vs DoD: Preger et al. (2020) NMC points and power-law fits
(D1 sect. 9.3.2), mission requirements and the EOSAT-1 point. Data: analysis/out/ch06_cycle_life.json."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
d = json.loads((VOL / "analysis/out/ch06_cycle_life.json").read_text())
FITS = {"NMC": (618.0, 1.88, "#1f4e79"), "NCA": (278.0, 2.08, "#c55a11"), "LFP": (6555.0, 1.11, "#2e7d32")}
dod = np.logspace(np.log10(0.05), 0, 200)
fig, ax = plt.subplots(figsize=(6.4, 4.0))
for k, (A, kk, col) in FITS.items():
    ax.plot(100 * dod, A * dod ** -kk, color=col, lw=1.3, label=f"{k} fit N = {A:.0f} DoD$^{{-{kk}}}$")
ax.plot([100, 60, 20], [430, 2750, 10750], "o", color="#1f4e79", ms=5, label="NMC measured (Preger 2020)")
ax.plot([100], [d["pcoe_b0005_cycles_80"]["value"]], "x", color="#1f1f1f", ms=6, label="NASA PCoE B0005 (100 % DoD)")
for yrs, ls in ((3, "--"), (5, ":")):
    ax.axhline(d[f"required_{yrs}yr"]["value"], color="#6e6e6e", lw=0.8, ls=ls)
    ax.text(5.3, d[f"required_{yrs}yr"]["value"] * 1.08, f"{yrs}-year LEO requirement", fontsize=7.2, color="#6e6e6e")
x = 100 * d["dod_nameplate"]["value"]; y = d["N_NMC_at_dod"]["value"]
ax.plot([x], [y], "s", color="#c55a11", ms=6)
ax.annotate("EOSAT-1, 13.3 % DoD", (x, y), (20, 6e4), fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.6))
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(5, 100); ax.set_ylim(50, 3e5)
ax.set_xticks([5, 10, 20, 50, 100]); ax.set_xticklabels(["5", "10", "20", "50", "100"])
ax.set_xlabel("Depth of discharge (%)"); ax.set_ylabel("Cycles to 80 % capacity"); ax.grid(alpha=0.25, which="both")
ax.legend(frameon=False, fontsize=7, loc="lower left")
fig.tight_layout(); fig.savefig(VOL / "figures/out/fig_s3_06_4_cycle_life.png", dpi=200, bbox_inches="tight")
