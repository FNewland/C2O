#!/usr/bin/env python3
"""Figure 9.1: IRI electron density along one EOSAT-1 orbit day (first 3 orbits shown),
F10.7 = 70/140/200, with umbra and invariant latitude >= 60 deg shaded.
Data: analysis/data/ch09_track_ne.npy, ch09_track_invlat.npy (from analysis/ch09_charging.py)."""
import numpy as np
import ch09_12_style as st
import matplotlib.pyplot as plt

st.apply()
d = np.load(st.ANALYSIS / "data" / "ch09_track_ne.npy")
inv = np.load(st.ANALYSIS / "data" / "ch09_track_invlat.npy")
t, shadow = d[:, 0], d[:, 4]
m = t <= 3 * 94.49
fig, ax = plt.subplots(figsize=(7.2, 3.6))
for k, (col, lab) in enumerate(zip([5, 6, 7], ["F10.7 = 70", "F10.7 = 140", "F10.7 = 200"])):
    ax.semilogy(t[m], d[m, col] * 1e-6, color=st.SERIES[k], label=lab)
ymin, ymax = 5e2, 3e6
ax.fill_between(t[m], ymin, ymax, where=shadow[m] > 0.5, color=st.C["grey_light"], alpha=0.45,
                lw=0, label="umbra")
ax.fill_between(t[m], ymin, ymax, where=inv[m] >= 60, color=st.C["band2"], alpha=0.9, lw=0,
                label="invariant latitude ≥ 60°", zorder=0)
ax.set_ylim(ymin, ymax)
ax.set_xlim(0, t[m].max())
ax.set_xlabel("Time from 2026-08-20 12:00 UTC (min)")
ax.set_ylabel("Electron density (cm$^{-3}$)")
ax.legend(loc="lower right", ncol=3)
st.save(fig, "fig_d3_09_1_ne_track")
