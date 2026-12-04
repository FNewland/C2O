#!/usr/bin/env python3
"""Figure 2.3 -- projected cell area per face over one orbit at the worst-generation beta,
nadir attitude, wings tracking (analysis/ch02_geometry.py)."""
import matplotlib.pyplot as plt
import s3a_style as st

st.apply()
d = st.data("ch02_geometry.json")["_proj_series"]
fig, ax = plt.subplots(figsize=(7.6, 3.6))
phi = d["phi_deg"]; ps = d["phi_s_deg"]
ax.axvspan(-180, -ps, color="#eeeeee", lw=0); ax.axvspan(ps, 180, color="#eeeeee", lw=0)
ax.text(-178, 0.215, "eclipse", fontsize=8, color=st.C[6]); ax.text(178, 0.215, "eclipse", fontsize=8, color=st.C[6], ha="right")
for k, col in zip(["wings (tracking)", "+X ram", "-X wake", "-Y", "+Z zenith"], st.C):
    ax.plot(phi, d[k], label=k, color=col)
ax.set_xlim(-180, 180); ax.set_xticks(range(-180, 181, 45)); ax.set_ylim(0, 0.24)
ax.set_xlabel("orbit angle from orbit noon (deg)"); ax.set_ylabel("projected cell area (m²)")
ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, 0.93))
ax.text(0, 0.005, "+Y body face dark all orbit at β = −30.7°", ha="center", fontsize=7.8, color=st.C[6])
st.save(fig, "fig_s3_02_3_faces")
