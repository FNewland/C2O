#!/usr/bin/env python3
"""Fig 9.1 -- Pc vs miss distance for several covariance sizes, and Pc vs covariance scale
(dilution) for the sample conjunction of Worked Example 9.1. Analytic small-HBR 2-D Pc."""
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parents[1] / "out" / "fig_l2_9_1_pc.png"
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white"})
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#6e6e6e"]
R, PTH = 0.5, 1e-4

fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.2))
d = np.linspace(0, 400, 801)
for s, c in zip((20, 50, 100, 300), C):
    pc = R * R / (2 * s * s) * np.exp(-d * d / (2 * s * s))
    a1.semilogy(d, pc, color=c, lw=1.6, label=f"σ = {s} m")
a1.axhline(PTH, color="k", lw=0.8, ls="--")
a1.text(395, PTH * 1.4, "threshold 10⁻⁴", ha="right", fontsize=8)
a1.set_ylim(1e-9, 1e-2); a1.set_xlim(0, 400)
a1.set_xlabel("miss distance in encounter plane (m)"); a1.set_ylabel("collision probability Pc")
a1.set_title("(a) isotropic covariance, HBR 0.5 m", fontsize=9, loc="left")
a1.legend(frameon=False, fontsize=8, loc="lower right")

xm, zm, sx, sz = 40.0, 150.0, 50.0, 300.0
k = np.logspace(-1.5, 1.2, 400)
for Rr, c, lab in ((0.5, C[0], "HBR 0.5 m"), (1.0, C[1], "HBR 1.0 m")):
    pc = Rr * Rr / (2 * k * k * sx * sz) * np.exp(-0.5 * ((xm / sx) ** 2 + (zm / sz) ** 2) / (k * k))
    a2.loglog(k, pc, color=c, lw=1.6, label=lab)
a2.axvline(1.0, color=C[4], lw=0.8, ls=":")
a2.text(1.05, 2e-9, "reported\ncovariance", fontsize=7.5, color=C[4])
a2.axhline(PTH, color="k", lw=0.8, ls="--")
a2.set_ylim(1e-9, 1e-3)
a2.set_xlabel("covariance scale factor k (σ → kσ)"); a2.set_ylabel("Pc")
a2.set_title("(b) dilution, Worked Example 9.1", fontsize=9, loc="left")
a2.legend(frameon=False, fontsize=8, loc="upper right")
fig.tight_layout()
fig.savefig(OUT, dpi=200)
print(OUT)
