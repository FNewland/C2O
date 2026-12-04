"""Figure 4.5: integral LET flux in silicon behind 1 g/cm^2 aluminium for the CREME-96 worst-day and
worst-5-minute solar-ion fluxes (ECSS-E-ST-10-04 Tables B-10, B-11; H, He, C, N, O, Fe, fully
ionised), EOSAT-1 orbit average and polar (no geomagnetic shielding), both with Earth shadowing.
Data: analysis/ch04_letflux_*.npz from analysis/ch04_let_spectra.py."""
import numpy as np
import matplotlib.pyplot as plt
from style_d3_ch01_04 import apply_style, save, C, ANALYSIS

apply_style()
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for tag, col, ls, lab in (("worst5min_polar", C["orange"], "-", "worst 5 min, polar"),
                          ("worst5min_orbitavg", C["orange"], "--", "worst 5 min, orbit average"),
                          ("worstday_polar", C["blue"], "-", "worst day, polar"),
                          ("worstday_orbitavg", C["blue"], "--", "worst day, orbit average")):
    d = np.load(ANALYSIS / f"ch04_letflux_{tag}.npz")
    ax.loglog(d["LET"], d["cum"], color=col, ls=ls, label=lab)
ax.set_xlim(0.01, 40); ax.set_ylim(1e-6, 1e4)
ax.set_xlabel("LET in Si (MeV cm$^2$/mg)"); ax.set_ylabel("Flux > LET (cm$^{-2}$ s$^{-1}$)")
ax.legend(fontsize=7.5)
save(fig, "fig_d3_04_5_letflux")
