#!/usr/bin/env python3
"""Figure 1.3 -- EOSAT-1 power topology: array, MPPT, battery bus, PDM lines with OC trips.

Data: sim/configs/eosat1/subsystems/eps.yaml power_lines, manual 01_eps.md PDM table,
eps_basic OC_THRESHOLDS; line powers and trip ratios from analysis/ch01_requirements.py.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import s3a_style as st

st.apply()
d = st.data("ch01_requirements.json")["oc_table"]
lines = ["obc", "ttc_rx", "ttc_tx", "payload", "fpa_cooler", "htr_bat", "htr_obc", "aocs_wheels", "prop"]
fig, ax = plt.subplots(figsize=(8.4, 5.0))
ax.set_xlim(0, 10); ax.set_ylim(-0.4, 9.6); ax.axis("off")


def box(x, y, w, h, txt, col, fs=8.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06", fc="white", ec=col, lw=1.4))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=fs, color=st.INK)


box(0.1, 6.6, 2.1, 2.6, "Solar array\n5 body panels 0.198 m²\n2 wings 0.240 m²\n(SADA, axis Y)\nstrings A / B", st.C[1])
box(0.1, 2.6, 2.1, 2.4, "Battery\nBPX 8S-1P\n100 Wh, 24.0–33.6 V\nheater 8 W (line 5)", st.C[2])
box(2.8, 6.9, 1.6, 2.0, "MPPT\n(η 0.97,\ncode const.)", st.C[0])
ax.plot([2.2, 2.8], [7.9, 7.9], color=st.INK, lw=1.4)
# bus
ax.plot([4.9, 4.9], [0.0, 9.2], color=st.C[0], lw=4)
ax.text(4.9, 9.35, "unregulated battery bus 24.0–33.6 V\n(bus cap 33.4 V in the simulator)", ha="center", fontsize=7.8, color=st.C[0])
ax.plot([4.4, 4.9], [7.9, 7.9], color=st.INK, lw=1.4)
ax.plot([2.2, 4.9], [3.8, 3.8], color=st.INK, lw=1.4)
ax.text(3.55, 4.0, "charge / discharge", ha="center", fontsize=7.5)
box(5.25, 0.0, 1.0, 9.2, "PDM-A\n(PDM-B\ncold\nstandby)", st.C[0], 7.8)
y0 = 8.6
for k, ln in enumerate(lines):
    y = y0 - k * 1.0
    r = d[ln]
    sw = "unswitched" if ln in ("obc", "ttc_rx") else "switched"
    col = st.C[3] if sw == "unswitched" else st.INK
    ax.plot([6.25, 6.9], [y, y], color=col, lw=1.3)
    ax.text(6.95, y, f"{k}  {ln}", va="center", fontsize=8, color=col, weight="semibold" if sw == "unswitched" else None)
    ax.text(8.55, y, f"{r['P_max_W']:.1f} W   trip {r['trip_A']:.1f} A   ×{r['trip_over_I33']:.1f}–{r['trip_over_I24']:.1f}",
            va="center", fontsize=7.4, color=st.C[6])
ax.text(8.55, 9.25, "max line power   OC trip   trip / line current\n(at 33.6 V – 24.0 V)", fontsize=7.2, color=st.C[6])
ax.text(6.95, -0.35, "unswitched lifelines in purple; load-shed order: payload, fpa_cooler, ttc_tx, aocs_wheels, prop",
        fontsize=7.2, color=st.C[6])
st.save(fig, "fig_s3_01_3_eosat1_topology")
