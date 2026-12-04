#!/usr/bin/env python3
"""Figure 9.3: internal-charging current density behind an aluminium shield,
AE-8 MAX (and MIN) along the EOSAT-1 track, against the NASA-HDBK-4002B guideline.
Data: analysis/data/ch09_internal.npy (from analysis/ch09_charging.py)."""
import numpy as np
import ch09_12_style as st
import matplotlib.pyplot as plt

st.apply()
d = np.load(st.ANALYSIS / "data" / "ch09_internal.npy")
t = d[:, 0]
fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.semilogy(t, d[:, 3], "o-", color=st.C["orange"], label="AE-8 MAX, peak along track")
ax.semilogy(t, d[:, 4], "s-", color=st.C["purple"], label="AE-8 MAX, worst 10-h mean")
ax.semilogy(t, d[:, 2], "o-", color=st.C["blue"], label="AE-8 MAX, orbit average")
ax.semilogy(t, d[:, 5], "o--", color=st.C["green"], label="AE-8 MIN, orbit average")
ax.axhline(0.1, color=st.C["ink"], lw=1.2)
ax.text(2.7, 0.115, "0.1 pA/cm² guideline (NASA-HDBK-4002B)", fontsize=8.5)
ax.axhline(0.01, color=st.C["grey"], lw=1.0, ls="--")
ax.text(2.7, 0.0115, "0.01 pA/cm² conservative value", fontsize=8.5, color=st.C["grey"])
ax.axvline(2.5, color=st.C["grey_light"], lw=1)
ax.text(2.55, 0.03, "EOSAT-1 X-1: 2.5 mm", fontsize=8, color=st.C["grey"])
ax.set_xlabel("Aluminium shield thickness (mm)")
ax.set_ylabel("Current density through one face (pA/cm²)")
ax.set_ylim(5e-6, 0.5)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, fontsize=8)
st.save(fig, "fig_d3_09_3_internal")
