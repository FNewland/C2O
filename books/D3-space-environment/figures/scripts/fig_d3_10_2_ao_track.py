#!/usr/bin/env python3
"""Figure 10.2: atomic-oxygen flux on EOSAT-1 faces and wings over two orbits,
F10.7 = 140, Ap = 15. Data: analysis/data/ch10_track_flux_F140.npy."""
import numpy as np
import ch09_12_style as st
import matplotlib.pyplot as plt

st.apply()
d = np.load(st.ANALYSIS / "data" / "ch10_track_flux_F140.npy")
t = d[:, 0]; m = t <= 2 * 94.49
names = ["+X (ram)", "−X (wake)", "+Y", "−Y (Sun side)", "+Z (zenith)", "−Z (nadir)", "wing front", "wing back"]
fig, ax = plt.subplots(figsize=(7.2, 3.8))
for i, (nm, col, lsty) in enumerate(zip(names, [st.C["blue"], None, st.C["orange"], st.C["gold"], st.C["green"], None, st.C["purple"], st.C["teal"]],
                                    ["-", None, "-", "--", "-", None, "-", "--"])):
    if col is None:
        continue
    ax.semilogy(t[m], d[m, 1 + i], color=col, ls=lsty, label=nm)
ax.set_ylim(1e10, 1e14)
ax.set_xlim(0, t[m].max())
ax.set_xlabel("Time from 2026-08-20 12:00 UTC (min)")
ax.set_ylabel("AO flux (atoms cm⁻² s⁻¹)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3)
ax.text(0.01, 0.03, "−X (wake) below 10⁻¹⁰ of ram; −Z overlaps +Z", transform=ax.transAxes, fontsize=8, color=st.C["grey"])
st.save(fig, "fig_d3_10_2_ao_track")
