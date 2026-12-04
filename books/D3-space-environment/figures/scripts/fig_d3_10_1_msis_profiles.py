#!/usr/bin/env python3
"""Figure 10.1: NRLMSIS 2.1 global-mean mass density and species number densities
vs altitude at F10.7 = 70/140/200, Ap = 15. Data: analysis/data/ch10_profiles.npz
(from analysis/ch10_ao_fluence.py)."""
import numpy as np
import ch09_12_style as st
import matplotlib.pyplot as plt

st.apply()
d = np.load(st.ANALYSIS / "data" / "ch10_profiles.npz")
h = d["alts"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 4.2), sharey=True)
for k, f in enumerate((70, 140, 200)):
    a1.semilogx(d[f"F{f}_MASS_DENSITY"], h, color=st.SERIES[k], label=f"F10.7 = {f}")
a1.axhspan(495.9, 523.0, color=st.C["band"], lw=0)
a1.text(2e-15, 528, "EOSAT-1 (WGS-84)", fontsize=8, color=st.C["grey"])
a1.set_xlabel("Mass density (kg/m³)"); a1.set_ylabel("Altitude (km)")
a1.legend(loc="upper right")
ls = {70: ":", 140: "-", 200: "--"}
for f in (70, 140, 200):
    for sp, col in (("O", st.C["blue"]), ("N2", st.C["orange"]), ("HE", st.C["green"]), ("H", st.C["purple"]), ("O2", st.C["gold"])):
        a2.semilogx(d[f"F{f}_{sp}"], h, color=col, ls=ls[f], lw=1.4,
                    label=(sp.replace("HE", "He").replace("N2", "N₂").replace("O2", "O₂") if f == 140 else None))
a2.axhspan(495.9, 523.0, color=st.C["band"], lw=0)
a2.set_xlabel("Number density (m⁻³)")
a2.set_xlim(1e9, 1e17)
a2.legend(loc="upper right")
a2.text(0.02, -0.2, "line style: solid F10.7 = 140, dotted 70, dashed 200", transform=a2.transAxes, fontsize=8, color=st.C["grey"])
a1.set_ylim(200, 800)
st.save(fig, "fig_d3_10_1_msis_profiles")
