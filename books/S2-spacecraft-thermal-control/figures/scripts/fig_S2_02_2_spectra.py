#!/usr/bin/env python3
"""Figure 2.2: solar and Earth spectra as blackbodies (5772 K scaled to 1361 W/m2 at 1 AU; 290 K exitance).

The NREL E-490 AM0 data could not be downloaded in this build (host unreachable), so the solar curve
is the blackbody approximation, labelled as such. Data: analysis/ch02_solar_spectrum.json.
Output: figures/out/fig_S2_02_2_spectra.png (200 dpi). CC BY 4.0.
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


d = json.loads((AN / "ch02_solar_spectrum.json").read_text())
lam = np.array(d["fig"]["lam_um"])
fig, ax = plt.subplots(figsize=(8, 4))
ax.loglog(lam, d["fig"]["sun_W_m2_um"], color=COLORS["accent_2"], label="Sun: 5772 K blackbody, irradiance at 1 AU (scaled to 1361 W/m²)")
ax.loglog(lam, d["fig"]["earth_W_m2_um"], color=COLORS["accent"], label="Earth: 290 K blackbody exitance")
ax.axvspan(0.2, 4.0, color=COLORS["band_2"], zorder=0)
ax.axvspan(4.0, 50, color=COLORS["band"], zorder=0)
p = d["planck"]
ax.text(0.25, 2e-2, f"solar band\n{100*p['sun_frac_below_um']['4.0']:.1f} % of sunlight below 4 µm\n(α is weighted here)", fontsize=8)
ax.text(6, 2e-2, f"infrared band\n{100*p['earth_frac_above_4um']:.2f} % of 290 K emission above 4 µm\n(ε is weighted here)", fontsize=8)
ax.set_xlim(0.2, 50)
ax.set_ylim(1e-2, 5e3)
ax.set_xlabel("Wavelength (µm)")
ax.set_ylabel("Spectral flux (W m⁻² µm⁻¹)")
ax.legend(loc="upper right", fontsize=8)
save(fig, "fig_S2_02_2_spectra")
