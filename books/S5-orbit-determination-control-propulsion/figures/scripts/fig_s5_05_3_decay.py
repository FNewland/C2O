#!/usr/bin/env python3
"""Figure 5.3: EOSAT-1 altitude decay from 513 km. B = 77.9 kg/m^2 with the
configuration's exponential model (mean, solar minimum = 0.35 x mean) and with
NRLMSIS 2.1 and the nominal solar-cycle prediction; and the geometry-based
B = 21.3 kg/m^2 with NRLMSIS 2.1 nominal. Data: analysis/ch05_lifetime.py.
Output: figures/out/fig_s5_05_3_decay.png (200 dpi)."""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
sys.path.insert(0, str(VOL / "analysis"))
import ch05_lifetime as L  # noqa: E402
from spacecdf_common.physics import disposal as scd  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white"})
t0 = 2026 + 231.5 / 365.25
nom = lambda h, t: scd.density_kg_m3(h, scd.f107_at(t, "nominal"))
cases = [
    ("B = 77.9, exponential, mean activity", 77.9, lambda h, t: L.rho_exp(h, 1.0), "#1f4e79", "-"),
    ("B = 77.9, exponential, solar minimum (0.35 × mean)", 77.9, lambda h, t: L.rho_exp(h, 0.35), "#1f4e79", "--"),
    ("B = 77.9, NRLMSIS 2.1, nominal cycle from Aug 2026", 77.9, nom, "#2e7d32", "-"),
    ("B = 21.3 (Sun-tracking wings), NRLMSIS 2.1, nominal cycle", 21.29, nom, "#c55a11", "-"),
]
fig, ax = plt.subplots(figsize=(6.5, 4.0))
for lab, B, fn, c, ls in cases:
    t, hist = L.life_circular(513.0, B, fn, t0=t0, return_history=True)
    hist = np.array(hist)
    ax.plot(hist[:, 0], hist[:, 1], color=c, ls=ls, lw=1.7, label=f"{lab}: {t:.1f} yr")
ax.axvline(5, color="#6e6e6e", lw=0.8, ls=":")
ax.text(5.2, 480, "5-year rule", fontsize=8, color="#6e6e6e")
ax.set_xlabel("Years after 20 August 2026")
ax.set_ylabel("Altitude (km)")
ax.set_xlim(0, 16); ax.set_ylim(100, 530)
ax.legend(frameon=False, fontsize=7.5, loc="lower left")
ax.grid(True, color="#e0e0e0", lw=0.5)
fig.tight_layout()
fig.savefig(VOL / "figures" / "out" / "fig_s5_05_3_decay.png", dpi=200)
