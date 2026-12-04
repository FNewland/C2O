#!/usr/bin/env python3
"""Figure 2.4 -- instantaneous generation over one orbit at the worst-generation beta, BOL and
3-year EOL (closed-form model of analysis/ch02_geometry.py), with orbit averages and the
simulator orbit averages (power_budget.py, NUMBERS H3)."""
import math
import numpy as np
import matplotlib.pyplot as plt
import s3a_style as st
import ch02_geometry as g

st.apply()
d = st.data("ch02_geometry.json")
b, f = d["worst_beta_case"]["value"]
phi = np.radians(np.linspace(-180, 180, 1441))
lit = np.abs(phi) < math.pi * (1 - f)
proj = sum(g.face_projection(b, phi).values())
fig, ax = plt.subplots(figsize=(7.6, 3.6))
for K, lab, col, key, sim in ((g.K_BOL, "BOL", st.C[0], "gen_BOL_worst_beta_W", 49.1),
                              (g.K_EOL, "EOL (3 yr)", st.C[1], "gen_EOL_worst_beta_W", 45.1)):
    P = K * proj * lit
    ax.plot(np.degrees(phi), P, color=col, label=f"{lab} instantaneous")
    ax.axhline(d[key]["value"], color=col, ls="--", lw=1.1)
    ax.text(-176, d[key]["value"] + 0.8, f"{lab} orbit average {d[key]['value']:.1f} W (simulator {sim} W)", fontsize=7.6, color=col)
ax.set_xlim(-180, 180); ax.set_xticks(range(-180, 181, 45)); ax.set_ylim(0, 85)
ax.set_xlabel("orbit angle from orbit noon (deg)"); ax.set_ylabel("generation after losses (W)")
ax.legend(loc="center", bbox_to_anchor=(0.5, 0.25))
st.save(fig, "fig_s3_02_4_gen_orbit")
