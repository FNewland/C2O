#!/usr/bin/env python3
"""Figure 4.2 -- diffraction PSF and MTF at 443 and 865 nm, F/2.8, with the pixel
and the detector Nyquist frequency (analysis/ch04_diffraction.json)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as cp  # noqa: E402
cp.apply_style()
import matplotlib.pyplot as plt  # noqa: E402

d = json.load(open(VOL / "analysis" / "ch04_diffraction.json"))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.0))
r = np.array(d["psf_r_um"])
for b, col in (("443", cp.COLORS["accent"]), ("865", cp.COLORS["accent_2"])):
    p = np.array(d["psf"][b])
    a1.plot(np.concatenate([-r[::-1], r]), np.concatenate([p[::-1], p]), color=col, label=f"{b} nm")
a1.axvspan(-2.75, 2.75, color=cp.COLORS["band"], zorder=0)
a1.text(0, 1.03, "one pixel (5.5 µm)", ha="center", fontsize=8)
a1.set_xlabel("Radius in the focal plane (µm)")
a1.set_ylabel("Normalised PSF")
a1.set_xlim(-10, 10)
a1.legend()
nu = np.array(d["mtf_nu_cymm"])
for b, col in (("443", cp.COLORS["accent"]), ("560", cp.COLORS["accent_3"]), ("665", cp.COLORS["accent_4"]), ("865", cp.COLORS["accent_2"])):
    a2.plot(nu, d["mtf_curves"][b], color=col, label=f"optics {b} nm")
a2.plot(nu, d["mtf_det"], color=cp.COLORS["grey"], ls="--", lw=1.3, label="detector aperture")
a2.axvline(90.91, color=cp.COLORS["ink"], lw=0.8)
a2.text(95, 0.92, "Nyquist\n90.9 cy/mm", fontsize=8)
a2.set_xlabel("Spatial frequency in the focal plane (cycles/mm)")
a2.set_ylabel("MTF")
a2.set_xlim(0, 450)
a2.legend(fontsize=8)
fig.tight_layout()
cp.save(fig, "fig_P1_04_2_psf_mtf", VOL / "figures" / "out")
