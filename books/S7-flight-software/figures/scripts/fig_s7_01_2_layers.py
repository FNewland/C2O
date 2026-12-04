#!/usr/bin/env python3
"""Figure 1.2: software layers of EOSAT-1's OBC. Data: manual/04_obdh.md §2-3, mcs/pus_services.yaml,
memory/memory_map.yaml, extension E-2 (RTEMS on GR712RC-class LEON3FT)."""
from _s7fig import plt, box, COLORS, save
fig, ax = plt.subplots(figsize=(10, 5.4)); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
# application stack (right)
box(ax, 3.4, 4.5, 6.4, 1.0, "Mission applications\nAOCS control, EPS load shed, TCS heaters, payload control, mode manager", fs=8.2)
box(ax, 3.4, 3.3, 6.4, 1.0, "PUS services: S1 S2 S3 S5 S6 S8 S9 S11 S12 S13 S15 S17 S18 S19 S20\nverification, housekeeping, events, memory, functions, time, schedule,\nmonitoring, large data, stores, test, OBCPs, event-action, parameters", fs=7.6)
box(ax, 3.4, 2.1, 6.4, 1.0, "Middleware\npacket router (APID 1), parameter pool, software bus or ports, FDIR hooks", fs=8.2)
box(ax, 3.4, 0.9, 3.1, 1.0, "RTEMS kernel\n(tasks, rate monotonic manager,\nsemaphores, timers)", fc="white", fs=7.8)
box(ax, 6.7, 0.9, 3.1, 1.0, "Board support and drivers\n(CAN, UART/FPGA registers,\nEDAC, timers, watchdog)", fc="white", fs=7.8)
ax.text(6.6, 5.75, "Application image (app_a, 512 KiB, APID 1)", ha="center", fontsize=9, weight="semibold", color=COLORS["accent"])
# boot loader (left)
box(ax, 0.2, 2.1, 2.8, 3.4, "Boot loader\n(boot PROM, APID 2)\n\nbeacon SID 11\nrestricted command set\nimage CRC check\nboot / reboot / select bus", fc=COLORS["band_2"], ec=COLORS["accent_2"], fs=8)
box(ax, 0.2, 0.9, 2.8, 1.0, "Minimal drivers\n(radio interface, timers)", fc="white", ec=COLORS["accent_2"], fs=7.8)
ax.add_patch(plt.Rectangle((0.1, 0.1), 9.8, 0.6, fc=COLORS["band"], ec=COLORS["accent"]))
ax.text(5.0, 0.4, "Hardware: LEON3FT, EDAC RAM and flash, companion FPGA, CAN controllers", ha="center", va="center", fontsize=8.5)
save(fig, "fig_s7_01_2_layers")
