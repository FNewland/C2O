#!/usr/bin/env python3
"""Figure 9.2: current balance of an all-conductive EOSAT-1 body, median IRI density
(F10.7 = 140), Te = 0.2 eV, in shadow. Data: analysis/data/ch09_iv.npy; floating
potential from analysis/ch09_charging.out.json."""
import numpy as np
import ch09_12_style as st
import matplotlib.pyplot as plt

st.apply()
d = np.load(st.ANALYSIS / "data" / "ch09_iv.npy")
j = st.load_json("ch09_charging.out.json")
phi_f = j["9b_body_float"]["median"]["phi_dark_V"]
n = j["9b_body_float"]["median"]["ne_m3"]
e = 1.602176634e-19
i_ion = e * n * j["9b_body_float"]["v_ram_m_s"] * j["9b_body_float"]["face_areas_m2"]["px"]
fig, ax = plt.subplots(figsize=(6.4, 3.8))
phi, net = d[:, 0], d[:, 1]
ax.plot(phi, (i_ion - net) * 1e6, color=st.C["blue"], label="electron current collected")
ax.plot(phi, np.full_like(phi, i_ion * 1e6), color=st.C["orange"], label="ram ion current")
ax.axvline(phi_f, color=st.C["grey"], ls="--", lw=1)
ax.annotate(f"floating potential {phi_f:.2f} V", xy=(phi_f, i_ion * 1e6), xytext=(-0.4, i_ion * 1e6 * 0.02),
            arrowprops=dict(arrowstyle="->", color=st.C["grey"]), fontsize=9)
ax.set_yscale("log")
ax.set_xlabel("Body potential relative to plasma (V)")
ax.set_ylabel("Current (µA)")
ax.set_xlim(-3, 1)
ax.legend(loc="lower right")
st.save(fig, "fig_d3_09_2_iv")
