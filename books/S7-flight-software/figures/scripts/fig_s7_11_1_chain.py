#!/usr/bin/env python3
"""Figure 11.1: the EOSAT-1 software upload chain from build to activation, with the
verification at each step. Data: memory/memory_map.yaml (app_b, limits), service_dispatch.py
(TC(6,2), TC(6,9) -> TM(6,10)), extension E-7 (OBC_SELECT_IMAGE, CRC-32 fallback)."""
from _s7fig import plt, box, arrow, COLORS, save
fig, ax = plt.subplots(figsize=(10.5, 4.6)); ax.set_xlim(0, 10.5); ax.set_ylim(0, 4.6); ax.axis("off")
steps = [("Build and\nreference copy", "tagged source,\nreproducible build,\nimage CRC"),
         ("Segment", "1024 x TC(6,2)\n512 octets each\nto app_b"),
         ("Uplink", "COP-1 AD service,\nFARM-1 window,\nS1 reports"),
         ("Check", "TC(6,9) over app_b\nCRC vs ground copy\n(16 x 32 KiB)"),
         ("Select [E-7]", "OBC_SELECT_IMAGE B\ncritical: arm, then\nexecute"),
         ("Boot and\nconfirm", "OBC_REBOOT; boot loader\nchecks CRC-32;\nsw_version, POST")]
x = 0.1
for i, (h, v) in enumerate(steps):
    box(ax, x, 2.6, 1.55, 1.2, h, fc=COLORS["band"], weight="semibold", fs=8.6)
    box(ax, x, 0.9, 1.55, 1.4, v, fc="white", fs=7.6)
    if i < len(steps) - 1:
        arrow(ax, (x + 1.55, 3.2), (x + 1.75, 3.2))
    x += 1.75
ax.text(0.1, 4.2, "Ground (configuration-controlled)", fontsize=8.5, color=COLORS["accent_2"], weight="semibold")
ax.text(5.35, 4.2, "Spacecraft", fontsize=8.5, color=COLORS["accent"], weight="semibold")
ax.plot([3.55, 3.55], [0.6, 4.4], color=COLORS["grey_light"], lw=1, ls="--")
ax.text(0.1, 0.25, "Each step has a pass/fail check; a failed check returns the chain to the previous step. app_a keeps running until the select and reboot.",
        fontsize=7.8, color=COLORS["grey"])
save(fig, "fig_s7_11_1_chain")
