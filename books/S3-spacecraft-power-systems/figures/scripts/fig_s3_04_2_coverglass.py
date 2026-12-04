#!/usr/bin/env python3
"""Figure 4.2 -- three-year fluence (Pmax) on the front of an EOSAT-1 cell versus ceria-doped
coverglass thickness, 513 km / 97.39 deg, infinite backshielding (analysis/ch04_array_fluence.py),
with the coverglass mass on the 0.438 m2 of cells."""
import matplotlib.pyplot as plt
import s3a_style as st

st.apply()
d = st.data("ch04_array_fluence.json")["_cover_curve"]
t = d["t_um"]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.semilogy(t, d["phi_e"], color=st.C[0], label="trapped electrons")
ax.semilogy(t, d["phi_p"], color=st.C[1], label="trapped protons (Pmax)")
ax.semilogy(t, [a + b for a, b in zip(d["phi_e"], d["phi_p"])], color=st.INK, lw=2.2, label="total")
ax.axvline(100, color=st.C[2], ls="--", lw=1.1); ax.text(104, 2.2e12, "EXT-S3-06\n100 µm", fontsize=8, color=st.C[2])
ax.set_xlabel("coverglass thickness, ceria-doped (µm)"); ax.set_ylabel("3-year fluence (1 MeV e/cm²)")
ax2 = ax.twiny(); ax2.set_xlim(ax.get_xlim())
ticks = [50, 100, 150, 200, 250, 300]
ax2.set_xticks(ticks); ax2.set_xticklabels([f"{2.554e3*tt*1e-6*0.438*1e3:.0f}" for tt in ticks], fontsize=8)
ax2.set_xlabel("coverglass mass on 0.438 m² of cells (g)", fontsize=8.5); ax2.grid(False)
ax.legend(loc="upper right")
st.save(fig, "fig_s3_04_2_coverglass")
