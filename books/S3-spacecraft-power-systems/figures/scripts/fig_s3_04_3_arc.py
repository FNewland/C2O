#!/usr/bin/env python3
"""Figure 4.3 -- geometry of a secondary arc between adjacent strings (schematic)."""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
import s3a_style as st

st.apply()
fig, ax = plt.subplots(figsize=(7.6, 3.2))
ax.set_xlim(0, 10); ax.set_ylim(0, 4.2); ax.axis("off")
ax.add_patch(Rectangle((0.3, 0.6), 9.4, 0.35, fc="#d9d9d9", ec=st.INK, lw=0.8))
ax.text(5, 0.25, "substrate (wing panel)", ha="center", fontsize=8)
for x0, lab, v in ((0.6, "string 1 (end cell)", "≈ +V (string voltage)"), (5.3, "string 2 (start cell)", "≈ 0 V")):
    ax.add_patch(Rectangle((x0, 0.95), 3.9, 0.35, fc=st.BAND, ec=st.C[0], lw=1.0))
    ax.add_patch(Rectangle((x0, 1.3), 3.9, 0.12, fc="#f4f8fb", ec=st.C[6], lw=0.6))
    ax.text(x0 + 1.95, 1.62, lab, ha="center", fontsize=8, color=st.C[0]); ax.text(x0 + 1.95, 0.72, v, ha="center", fontsize=7.6, color=st.C[6])
ax.text(2.55, 2.0, "coverglass charges negative\n(wake / auroral electrons)", ha="center", fontsize=7.6, color=st.C[3])
ax.add_patch(FancyArrowPatch((4.45, 1.15), (5.35, 1.15), arrowstyle="<|-|>", mutation_scale=10, color=st.C[1], lw=1.3))
ax.text(4.9, 2.55, "gap: trigger (ESD) arc at the\ntriple junction, then the\narray drives a sustained arc\nif ΔV and current are large", ha="center", fontsize=7.6, color=st.C[1])
ax.plot([4.9, 4.9], [1.25, 2.4], color=st.C[1], lw=0.8, ls=":")
ax.text(6.9, 3.2, "Mitigations: layout that keeps adjacent-cell\nΔV small, grouting the gap, string\nblocking diodes, current limiting,\nconductive coverglass coating", fontsize=7.6, color=st.C[2])
st.save(fig, "fig_s3_04_3_arc")
