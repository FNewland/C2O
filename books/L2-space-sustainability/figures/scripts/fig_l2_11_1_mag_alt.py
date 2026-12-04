#!/usr/bin/env python3
"""Fig 11.1 -- apparent magnitude at zenith (phase angle 75 deg, the DQS normalisation) of a
diffuse Lambert sphere with EOSAT-1's tumbling area (0.214 m2) and of a 6 m2 payload (the
SER2026 average active LEO payload area), reflectance 0.223 (EOSAT-1 area-weighted, tcs.yaml),
against the DQSCRP17 recommendation 7.0 + 2.5 log10(h/550) with its Vmag 7 floor.
Same formula as analysis/ch11_brightness.py (B5)."""
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parents[1] / "out" / "fig_l2_11_1_mag_alt.png"
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
MSUN, RHO, PH = -26.76, 0.223, math.radians(75.0)
h = np.linspace(300, 1300, 200)
def m(A):
    I = 2 * RHO * A / (3 * math.pi ** 2) * (math.sin(PH) + (math.pi - PH) * math.cos(PH))
    return MSUN - 2.5 * np.log10(I / (h * 1e3) ** 2)
fig, ax = plt.subplots(figsize=(6.2, 3.6))
ax.plot(h, m(0.214), color="#1f4e79", lw=1.8, label="EOSAT-1 equivalent (0.214 m²)")
ax.plot(h, m(6.0), color="#c55a11", lw=1.8, label="average LEO payload (6 m²)")
rec = 7.0 + 2.5 * np.log10(h / 550)
ax.plot(h, rec, color="k", lw=0.9, ls="--", label="7.0 + 2.5 log₁₀(h/550 km)")
ax.plot(h, np.maximum(rec, 7.0), color="k", lw=1.6, label="limit with Vmag 7 floor")
ax.axvline(513, color="#6e6e6e", lw=0.8, ls=":")
ax.text(518, 3.2, "513 km", color="#6e6e6e", fontsize=8)
ax.fill_between(h, np.maximum(rec, 7.0), 2.5, color="#fdf0e6", zorder=0)
ax.text(1250, 3.0, "brighter than\nrecommended", ha="right", fontsize=8, color="#c55a11")
ax.set_ylim(10.5, 2.5)
ax.set_xlabel("altitude (km)"); ax.set_ylabel("apparent V magnitude at zenith (brighter ↑)")
ax.legend(frameon=False, fontsize=7.5, loc="lower right")
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
