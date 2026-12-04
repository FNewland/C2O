#!/usr/bin/env python3
"""Fig. 11.2 -- Field of the EOSAT-1 residual dipole (aocs.yaml, 0.0112 A m2) against distance, axial and
equatorial, with the GEVS +/-1 nT field tolerance and the V1-X11 acceptance dipole."""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle, Polygon
try:
    from c2o_core.plotting import apply_style, COLORS
    apply_style()
except Exception:
    COLORS = {"ink": "#1f1f1f", "accent": "#1f4e79", "accent_2": "#c55a11", "accent_3": "#2e7d32", "accent_4": "#6a1b9a", "grey": "#6e6e6e", "grey_light": "#bdbdbd", "band": "#e8eef5"}

import yaml
OUT = HERE.parent / "out" / "fig_v1_11_3_dipole.png"
a = yaml.safe_load(open(HERE.parents[3] / "sim/configs/eosat1/subsystems/aocs.yaml"))
m = float(np.linalg.norm(a["disturbances"]["residual_dipole_am2"]))
mu0 = 4e-7 * math.pi
r = np.geomspace(0.3, 3, 300)
fig, ax = plt.subplots(figsize=(7.5, 4.2))
ax.loglog(r, mu0 * m / (2 * math.pi * r ** 3) * 1e9, color=COLORS["accent"], label=f"axial, |m| = {m:.4f} A·m²")
ax.loglog(r, mu0 * m / (4 * math.pi * r ** 3) * 1e9, color=COLORS["accent"], ls="--", label="equatorial (half the axial)")
ax.loglog(r, mu0 * 0.02 / (2 * math.pi * r ** 3) * 1e9, color=COLORS["accent_2"], label="axial, 0.02 A·m² acceptance (V1-X11)")
ax.axhspan(0.01, 1.0, color=COLORS["band"], label="below the ±1 nT GEVS field tolerance")
r1 = (mu0 * m / (2 * math.pi * 1e-9)) ** (1 / 3)
ax.axvline(r1, color=COLORS["grey"], lw=0.8); ax.text(r1 * 1.03, 30, f"{r1:.2f} m", fontsize=8)
ax.set_xlim(0.3, 3); ax.set_ylim(0.05, 200)
ax.set_xlabel("Distance from the dipole centre (m)"); ax.set_ylabel("Field magnitude (nT)")
ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
