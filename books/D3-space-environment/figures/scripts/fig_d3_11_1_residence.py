#!/usr/bin/env python3
"""Figure 11.1: surface residence time of a condensed molecule vs surface temperature
(Frenkel relation, tau0 = 1e-13 s) for desorption energies 60, 80 and 100 kJ/mol, with the
EOSAT-1 FPA (-15 C), imager structure (+12 C) and decontamination (+50 C) temperatures.
Data: analysis/data/ch11_residence.npy (from analysis/ch11_contamination.py)."""
import numpy as np
import ch09_12_style as st
import matplotlib.pyplot as plt

st.apply()
d = np.load(st.ANALYSIS / "data" / "ch11_residence.npy")
fig, ax = plt.subplots(figsize=(6.8, 4.0))
for k, E in enumerate((60, 80, 100)):
    ax.semilogy(d[:, 0], d[:, k + 1], color=st.SERIES[k], label=f"$E_d$ = {E} kJ/mol")
for y, lab in ((94.49 * 60, "one orbit"), (86400, "one day"), (2 * 365.25 * 86400, "two years")):
    ax.axhline(y, color=st.C["grey_light"], lw=1)
    ax.text(62, y * 1.4, lab, fontsize=8, color=st.C["grey"])
for x, lab in ((-15, "FPA −15 °C"), (12, "imager +12 °C"), (50, "decontamination +50 °C")):
    ax.axvline(x, color=st.C["grey"], ls="--", lw=1)
    ax.text(x + 1, 3e-4, lab, rotation=90, fontsize=8, color=st.C["grey"], va="bottom")
ax.set_xlim(-60, 80); ax.set_ylim(1e-4, 1e12)
ax.set_xlabel("Surface temperature (°C)")
ax.set_ylabel("Residence time (s)")
ax.legend(loc="upper right")
st.save(fig, "fig_d3_11_1_residence")
