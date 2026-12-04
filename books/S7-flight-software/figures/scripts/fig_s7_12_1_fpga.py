#!/usr/bin/env python3
"""Figure 12.1: functions of the EOSAT-1 companion FPGA (extension E-1) and their interfaces.
Data: E-1, rfsim.yaml (1115-octet frames, VC 0/1/7, SCID 1, RS on, convolutional off),
ttc.yaml (1/16/128 kbit/s TM, 4 kbit/s TC)."""
from _s7fig import plt, box, arrow, COLORS, save
fig, ax = plt.subplots(figsize=(10.5, 5.6)); ax.set_xlim(0, 10.5); ax.set_ylim(0, 5.8); ax.axis("off")
ax.add_patch(plt.Rectangle((2.2, 0.3), 5.9, 5.2, fc="none", ec=COLORS["accent_2"], lw=1.2, ls="--"))
ax.text(2.3, 5.25, "Companion FPGA, 20 MHz system clock [E-1]", fontsize=8.5, color=COLORS["accent_2"], weight="semibold")
box(ax, 0.1, 2.3, 1.7, 1.6, "LEON3FT\nmemory bus\n(registers,\nIRQ, DMA)", fc="white")
box(ax, 2.5, 3.9, 1.9, 1.05, "Register file\nand interrupt\ncontroller", fs=8)
box(ax, 4.7, 3.9, 1.6, 1.05, "TM frame\ngenerator\nVC 0/1/7, FECF", fs=8)
box(ax, 6.5, 3.9, 1.4, 1.05, "RS(255,223)\nI = 5", fs=8)
box(ax, 6.5, 2.65, 1.4, 1.0, "randomiser\n+ ASM", fs=8)
box(ax, 4.7, 1.45, 1.6, 1.0, "TC decoder:\nCLTU search,\nBCH(63,56)", fs=8)
box(ax, 2.5, 1.45, 1.9, 1.0, "TC frame buffer\n(<= 1024 octets)", fs=8)
box(ax, 2.5, 0.45, 5.4, 0.75, "Independent watchdog and reconfiguration FSM\n(60 s, reset to boot loader, OBC-A/B switch)", fs=7.8, fc=COLORS["band_2"], ec=COLORS["accent_2"])
box(ax, 8.6, 2.65, 1.8, 2.3, "S-band radio\nTM bit stream\n1/16/128 kbit/s\n\nTC bit stream\n4 kbit/s", fc="white", fs=8)
arrow(ax, (1.8, 3.4), (2.5, 4.3), both=True)
arrow(ax, (4.4, 4.42), (4.7, 4.42))
arrow(ax, (6.3, 4.42), (6.5, 4.42))
arrow(ax, (7.2, 3.9), (7.2, 3.65))
arrow(ax, (7.9, 3.15), (8.6, 3.6), "CDC", off=(0, 0.05))
arrow(ax, (8.6, 2.9), (6.3, 1.95), "CDC", off=(0.3, -0.25))
arrow(ax, (4.7, 1.95), (4.4, 1.95))
arrow(ax, (3.45, 2.45), (3.45, 3.9))
arrow(ax, (1.8, 2.6), (2.5, 0.85), "kick", off=(-0.35, 0.0))
save(fig, "fig_s7_12_1_fpga")
