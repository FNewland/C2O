#!/usr/bin/env python3
"""Figure 12.1: incident environmental flux (direct solar + albedo + Earth IR) on EOSAT-1's
body faces and wing over one orbit at beta = -20.8 deg (longest eclipse), nominal attitude,
simulation.yaml environment (1361 W/m2, albedo 0.30, OLR 237 W/m2).
Data: analysis/data/ch12_orbit_flux_long.npy (from analysis/ch12_thermal_env.py)."""
import numpy as np
import ch09_12_style as st
import matplotlib.pyplot as plt

st.apply()
d = np.load(st.ANALYSIS / "data" / "ch12_orbit_flux_long.npy")
t, sh = d[:, 0], d[:, 1]
names = ["+X (ram)", "−X (wake)", "+Y", "−Y (Sun side)", "+Z (zenith)", "−Z (nadir)", "wing front", "wing back"]
cols = [st.C["blue"], st.C["teal"], st.C["grey"], st.C["gold"], st.C["green"], st.C["orange"], st.C["purple"], st.C["purple"]]
lss = ["-", ":", "-", "--", "-", "-", "-", "--"]
fig, ax = plt.subplots(figsize=(7.2, 4.0))
ax.fill_between(t, 0, 1450, where=sh > 0.5, color=st.C["grey_light"], alpha=0.45, lw=0, label="umbra")
for i, nm in enumerate(names):
    tot = d[:, 2 + 3 * i] + d[:, 3 + 3 * i] + d[:, 4 + 3 * i]
    ax.plot(t, tot, color=cols[i], ls=lss[i], lw=1.6, label=nm)
ax.set_xlim(0, t.max()); ax.set_ylim(0, 1450)
ax.set_xlabel("Time from 2026-11-23 12:00 UTC (min), β = −20.8°")
ax.set_ylabel("Incident flux (W/m²)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3)
st.save(fig, "fig_d3_12_1_face_flux")
