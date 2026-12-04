#!/usr/bin/env python3
"""Figure 5.2: EOSAT-1 projected area along the velocity over one orbit with the
single-axis drive tracking the Sun (geometry.yaml, eps.yaml), the orbit mean,
the body ram face and the configured 0.07 m^2. Data: analysis/ch05_projected_area.py.
Output: figures/out/fig_s5_05_2_area.png (200 dpi)."""
import sys, math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
sys.path.insert(0, str(VOL / "analysis"))
import ch05_projected_area as P  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white"})
a_body, a_w = P.geometry()
phi, A = P.area_series(a_body, a_w)
deg = np.degrees(phi)
fig, ax = plt.subplots(figsize=(6.5, 3.6))
half = 180 * P.ECL_FRAC
ax.axvspan(180 - half, 180 + half, color="#e8eef5", label="Eclipse (fraction 0.355)")
ax.plot(deg, A, color="#1f4e79", lw=1.8, label="Projected area, wings tracking the Sun")
ax.axhline(A.mean(), color="#c55a11", lw=1.2, ls="--", label=f"Orbit mean {A.mean():.3f} m²")
ax.axhline(a_body, color="#2e7d32", lw=1.2, ls="-.", label=f"Body ram face {a_body:.4f} m²")
ax.axhline(0.07, color="#6e6e6e", lw=1.2, ls=":", label="Configured drag area 0.07 m²")
ax.set_xlabel("Orbit angle from orbit noon (deg)")
ax.set_ylabel("Area normal to velocity (m²)")
ax.set_xlim(0, 360); ax.set_ylim(0, 0.42); ax.set_xticks(range(0, 361, 45))
ax.legend(frameon=False, fontsize=7.5, loc="upper center", ncol=2)
ax.grid(True, color="#e0e0e0", lw=0.5)
fig.tight_layout()
fig.savefig(VOL / "figures" / "out" / "fig_s5_05_2_area.png", dpi=200)
