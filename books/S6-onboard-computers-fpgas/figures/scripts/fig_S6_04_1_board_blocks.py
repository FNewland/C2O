"""Figure 4.1: block diagram of one EOSAT-1 OBC board built around the GR712RC
([GR712RC] product page; manual 04 §2.1; memory_map.yaml; E1-E3)."""
from _s6style_ch01_04 import *

style()
fig, ax = canvas(7.6, 5.0, (0, 10), (0, 6.6))
# processor
box(ax, 3.3, 2.6, 3.4, 2.2, "", fc=LIGHT, ec=BLUE, lw=1.6)
ax.text(5.0, 4.55, "GR712RC  (2 x LEON3FT, 80 MHz)", ha="center", fontsize=8, fontweight="bold")
for i, s in enumerate(["memory controller\n+ EDAC", "192 KiB on-chip\nRAM + EDAC", "timers +\nwatchdog", "DSU / JTAG"]):
    box(ax, 3.45 + (i % 2) * 1.65, 3.45 - (i // 2) * 0.75, 1.5, 0.65, s, fc="white", ec=BLUE, fs=6.5)
# memories
box(ax, 0.2, 5.2, 2.5, 0.9, "Boot PROM 2 x 64 KiB\nprimary + backup boot\n(write-protected)", fc=LIGHT2, ec=ORANGE, fs=6.8)
box(ax, 0.2, 4.0, 2.5, 0.9, "SDRAM 256 MiB\n32 data + 16 check bits\n(Reed-Solomon EDAC)", fc=LIGHT2, ec=ORANGE, fs=6.8)
box(ax, 0.2, 2.8, 2.5, 0.9, "NOR flash 16 MiB\n2 images, config,\nS15 packet stores", fc=LIGHT2, ec=ORANGE, fs=6.8)
box(ax, 0.2, 1.6, 2.5, 0.9, "Mass memory 2 GB flash\n(archive, uploads)", fc=LIGHT2, ec=ORANGE, fs=6.8)
for y in (5.65, 4.45, 3.25, 2.05):
    arrow(ax, (2.7, y), (3.3, min(max(y, 2.8), 4.6)), color=ORANGE, both=True)
# clock and reset
box(ax, 3.3, 5.3, 1.6, 0.85, "TCXO\n12 ppm", fc="white", ec=GREY, fs=7)
box(ax, 5.1, 5.3, 1.6, 0.85, "Reset supervisor\n(POR, brown-out)", fc="white", ec=GREY, fs=6.8)
arrow(ax, (4.1, 5.3), (4.1, 4.8), color=GREY); arrow(ax, (5.9, 5.3), (5.9, 4.8), color=GREY)
box(ax, 7.3, 5.3, 2.4, 0.85, "External watchdog\n(independent clock)", fc="white", ec=GREY, fs=6.8)
arrow(ax, (7.3, 5.72), (6.7, 5.72), color=GREY)
arrow(ax, (6.7, 4.3), (7.9, 5.3), color=GREY, ls="--")
ax.text(7.75, 4.55, "kick (GPIO)", fontsize=6.5, color=GREY)
# interfaces
box(ax, 7.3, 3.7, 2.4, 0.75, "2 x CAN transceivers\n(CAN-A, CAN-B)", fc=LIGHT3, ec=GREEN, fs=6.8)
box(ax, 7.3, 2.8, 2.4, 0.7, "RS-422 / UART to\nTT&C and payload", fc=LIGHT3, ec=GREEN, fs=6.8)
box(ax, 7.3, 1.9, 2.4, 0.7, "SPI / I2C / GPIO\n(sensors, discretes)", fc=LIGHT3, ec=GREEN, fs=6.8)
for y in (4.07, 3.15, 2.25):
    arrow(ax, (6.7, min(max(y, 2.7), 4.6)), (7.3, y), color=GREEN, both=True)
# power
box(ax, 3.3, 0.4, 3.4, 1.4, "Point-of-load converters\n3.3 V and 1.8 V rails\nfrom the 24-33.6 V bus (line 0)\nhold-up capacitance, current sense", fc="#fff8e1", ec=GOLD, fs=6.8)
arrow(ax, (5.0, 1.8), (5.0, 2.6), color=GOLD)
box(ax, 0.2, 0.4, 2.5, 0.9, "Connector: power,\nCAN, RS-422, debug\n(debug closed for flight)", fc="white", ec=GREY, fs=6.6)
arrow(ax, (2.7, 0.85), (3.3, 0.95), color=GREY)
save(fig, "fig_S6_04_1_board_blocks")
