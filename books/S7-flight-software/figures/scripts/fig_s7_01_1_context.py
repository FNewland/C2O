#!/usr/bin/env python3
"""Figure 1.1: context of the EOSAT-1 on-board software. Data: manual/04_obdh.md §2-3,
extension E-1 (companion FPGA), rfsim.yaml (frame length, SCID), ttc.yaml (rungs, TC rate)."""
from _s7fig import plt, box, arrow, COLORS, save
fig, ax = plt.subplots(figsize=(10, 5.6)); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
box(ax, 0.1, 4.3, 1.6, 1.1, "Ground segment\nMCS, FOP-1,\nplanning", fc=COLORS["band_2"], ec=COLORS["accent_2"])
box(ax, 2.1, 4.3, 1.7, 1.1, "S-band radio\nTC 4 kbit/s\nTM 1/16/128 kbit/s", fc="white", fs=8)
ax.add_patch(plt.Rectangle((4.2, 1.75), 5.65, 4.1, fc="none", ec=COLORS["accent"], lw=1.2, ls="--"))
ax.text(4.3, 5.6, "OBC-A (OBC-B is a cold spare of the same design)", fontsize=8.5, color=COLORS["accent"], weight="semibold")
box(ax, 4.4, 3.95, 2.4, 1.45, "Companion FPGA [E-1]\nCLTU/BCH decode,\nTM framing, ASM,\nrandomiser, RS(255,223),\nindependent watchdog", fc=COLORS["band_2"], ec=COLORS["accent_2"], fs=7.6)
box(ax, 7.35, 2.0, 2.35, 3.4, "LEON3FT processor\n80 MHz, RTEMS\n\nBoot loader (APID 2)\nApplication (APID 1)\n\n15 PUS services\n220 telecommands", fs=8)
box(ax, 4.4, 2.0, 2.4, 1.5, "Memory\n256 MB EDAC RAM\n2 GB EDAC flash\nboot PROM 2 x 64 KiB", fc="white", fs=7.8)
box(ax, 4.4, 0.15, 5.3, 1.0, "Dual CAN bus (A + B)\nEPS, AOCS, TCS, TTC, propulsion, payload (20 000 MB image memory)", fc="white", fs=8)
arrow(ax, (1.7, 4.85), (2.1, 4.85), both=True)
arrow(ax, (3.8, 4.85), (4.4, 4.85), both=True)
ax.text(4.0, 4.95, "coded\nbits", ha="center", fontsize=7.5, color=COLORS["grey"])
arrow(ax, (6.8, 4.85), (7.35, 4.85), both=True)
arrow(ax, (6.8, 4.25), (7.35, 4.25), color=COLORS["accent_2"])
ax.text(7.08, 3.7, "frames,\npackets,\nreset", ha="center", fontsize=7, color=COLORS["grey"])
arrow(ax, (6.8, 2.75), (7.35, 2.75), both=True)
arrow(ax, (8.5, 2.0), (8.5, 1.15), both=True)
ax.text(8.65, 1.45, "CAN A/B", fontsize=7.5, color=COLORS["grey"])
save(fig, "fig_s7_01_1_context")
