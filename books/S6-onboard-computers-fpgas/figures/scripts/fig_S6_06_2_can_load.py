#!/usr/bin/env python3
"""Fig 6.2 -- EOSAT-1 housekeeping CAN bus load against bit rate, default and all SIDs, no and
worst-case stuffing (analysis/ch06_can_load.py model)."""
import numpy as np
from s6_ch05_08_style import apply, save, C
import matplotlib.pyplot as plt
from ch06_can_load import bus_bits_per_s, pay

apply()
br = np.logspace(np.log10(20e3), 6, 100)
fig, ax = plt.subplots(figsize=(6.2, 3.5))
for lab, sids, col in (("default SIDs 1, 11", [1, 11], C["green"]), ("all eleven SIDs", sorted(pay), C["red"])):
    lo = bus_bits_per_s(sids, "none")[0]; hi = bus_bits_per_s(sids, "worst")[0]
    ax.fill_between(br / 1e3, lo / br * 100, hi / br * 100, color=col, alpha=0.3, lw=0)
    ax.loglog(br / 1e3, hi / br * 100, color=col, lw=1.6, label=f"{lab} (band: no to worst-case stuffing)")
ax.axhline(30, color=C["grey"], lw=0.9, ls="--"); ax.text(22, 33, "30 % design ceiling (assumed)", fontsize=8, color=C["grey"])
for b in (125, 250, 500, 1000): ax.axvline(b, color=C["light"], lw=0.6)
ax.set_xlabel("CAN bit rate (kbit/s)"); ax.set_ylabel("Bus load (%)")
ax.set_xlim(20, 1000); ax.set_ylim(0.1, 100)
ax.legend(loc="upper right", fontsize=8)
save(fig, "fig_S6_06_2_can_load")
