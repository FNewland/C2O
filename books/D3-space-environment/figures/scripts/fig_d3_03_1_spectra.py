"""Figure 3.1: orbit-averaged integral trapped spectra for EOSAT-1 (7 days, 60 s), AP-8 MIN/MAX
and AE-8 MAX/MIN with the model-epoch field, and AP-8 MIN / AE-8 MAX with the 2025 IGRF field
(method B). Data: analysis/ch03_spectra.npz from analysis/ch03_trapped_spectra.py."""
import numpy as np
import matplotlib.pyplot as plt
from style_d3_ch01_04 import apply_style, save, C, ANALYSIS

apply_style()
d = np.load(ANALYSIS / "ch03_spectra.npz")
fig, (a, b) = plt.subplots(1, 2, figsize=(7.4, 3.4))
EP = d["EP"]; m = EP < 400
a.loglog(EP[m], d["AP8MIN"][m], color=C["blue"], label="AP-8 MIN")
a.loglog(EP[m], d["AP8MAX"][m], color=C["orange"], label="AP-8 MAX")
a.loglog(EP[m], d["B_p"][m], color=C["blue"], ls="--", label="AP-8 MIN, IGRF 2025 field")
a.set_xlabel("Proton energy E (MeV)"); a.set_ylabel("Orbit-average flux > E (cm$^{-2}$ s$^{-1}$)")
a.legend(fontsize=7.5); a.set_title("Trapped protons", fontsize=9)
EE = d["EE"]; m = (EE > 0.05) & (d["AE8MAX"] > 0)
b.loglog(EE[m], d["AE8MAX"][m], color=C["orange"], label="AE-8 MAX")
b.loglog(EE[m], d["AE8MIN"][m], color=C["blue"], label="AE-8 MIN")
b.loglog(EE[m], d["B_e"][m], color=C["orange"], ls="--", label="AE-8 MAX, IGRF 2025 field")
b.set_xlabel("Electron energy E (MeV)"); b.set_title("Trapped electrons", fontsize=9)
b.legend(fontsize=7.5)
save(fig, "fig_d3_03_1_spectra")
