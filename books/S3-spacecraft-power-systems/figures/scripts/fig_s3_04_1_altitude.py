#!/usr/bin/env python3
"""Figure 4.1 -- three-year 1 MeV electron-equivalent fluence (Pmax) behind 100 um ceria-doped
coverglass, infinite backshielding, trapped electrons (AE8 MAX) and protons (AP8 MAX), versus
altitude at the EOSAT-1 inclination. Data: Anspaugh (1996) Tables 9-44..9-52, interpolated by
analysis/ch04_array_fluence.py. (Replaces the AE9/AP9 spectrum figure of the plan.)"""
import matplotlib.pyplot as plt
import s3a_style as st

st.apply()
s = st.data("ch04_array_fluence.json")["_alt_series"]
alt = [r["alt"] for r in s]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.semilogy(alt, [r["e"] for r in s], "o-", color=st.C[0], ms=3.5, label="trapped electrons")
ax.semilogy(alt, [r["p"] for r in s], "s-", color=st.C[1], ms=3.5, label="trapped protons (Pmax)")
ax.semilogy(alt, [r["tot"] for r in s], "-", color=st.INK, lw=2.2, label="total")
ax.axvline(513, color=st.C[2], ls="--", lw=1.1); ax.text(518, 3e12, "EOSAT-1\n513 km", fontsize=8, color=st.C[2])
ax.set_xlabel("circular-orbit altitude (km)"); ax.set_ylabel("3-year fluence (1 MeV e/cm²)")
ax.set_xlim(250, 850); ax.legend(loc="upper left")
st.save(fig, "fig_s3_04_1_altitude")
