#!/usr/bin/env python3
"""Figure 3.1: idealised spectral reflectance of a white paint, a polished metal and a black paint,
against the normalised solar (5772 K) and 290 K blackbody curves. Step spectra are schematic
(labelled as such); solar-weighted alpha and 290 K-weighted eps of each step spectrum are computed
here and printed in the legend. Output: figures/out/fig_S2_03_1_spectral.png. CC BY 4.0.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS, SERIES  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

apply_style()
AN = VOL / "analysis"
OUT = VOL / "figures" / "out"


def save(fig, name):
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight")
    print(p)

H, C, KB = 6.62607015e-34, 2.99792458e8, 1.380649e-23
lam = np.logspace(np.log10(0.2), np.log10(50), 2000)


def planck(l_um, T):
    l = l_um * 1e-6
    with np.errstate(over="ignore"):
        return 1 / l ** 5 / np.expm1(H * C / (l * KB * T))


sun, earth = planck(lam, 5772), planck(lam, 290)
w_s, w_e = sun / np.trapezoid(sun, lam), earth / np.trapezoid(earth, lam)
spectra = {"white paint (schematic)": np.where(lam < 0.38, 0.10, np.where(lam < 2.5, 0.88, 0.08)),
           "polished aluminium (schematic)": np.full_like(lam, 0.0) + np.where(lam < 0.8, 0.88, 0.96),
           "black paint (schematic)": np.full_like(lam, 0.05)}
fig, ax = plt.subplots(figsize=(8.5, 4))
ax.fill_between(lam, 0, sun / sun.max(), color=COLORS["band_2"], label="Sun 5772 K (normalised)")
ax.fill_between(lam, 0, earth / earth.max(), color=COLORS["band"], label="290 K (normalised)")
for k, (lab, r) in enumerate(spectra.items()):
    a = np.trapezoid((1 - r) * w_s, lam)
    e = np.trapezoid((1 - r) * w_e, lam)
    ax.semilogx(lam, r, color=SERIES[k], label=f"{lab}: α = {a:.2f}, ε = {e:.2f}")
ax.set_xlim(0.2, 50)
ax.set_ylim(0, 1.05)
ax.set_xlabel("Wavelength (µm)")
ax.set_ylabel("Spectral reflectance ρ(λ); curves normalised")
ax.legend(fontsize=7.5, loc="center right")
save(fig, "fig_S2_03_1_spectral")
