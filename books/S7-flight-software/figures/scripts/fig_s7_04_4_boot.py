#!/usr/bin/env python3
"""Figure 4.4: EOSAT-1 boot state machine as the manual describes it, with the event IDs that mark the
transitions. Data: manual/04_obdh.md §3 (states, 10 s auto-boot, three-reset rule), obdh_basic.py
boot_state values 0-3, events/event_catalog.yaml (0x0051, 0x0052, 0x0054) and obdh_basic.py event IDs
(0x0303 WATCHDOG_TIMEOUT, 0x0305 BOOT_FAILURE, 0x0310 BOOT_COMPLETE)."""
from matplotlib.patches import FancyArrowPatch
from _s7fig import plt, box, arrow, COLORS, save
fig, ax = plt.subplots(figsize=(10, 5.8)); ax.set_xlim(0, 10); ax.set_ylim(0, 6.6); ax.axis("off")
G = COLORS["band_2"]; E = COLORS["accent_2"]; gr = COLORS["grey"]
box(ax, 0.1, 4.0, 1.6, 0.9, "Separated,\nOBC off\n(30 min timer)", fc="white", fs=7.6)
box(ax, 2.3, 3.8, 2.3, 1.3, "BOOT LOADER\nboot_state 0, sw_image 0\nAPID 2, beacon SID 11,\nrestricted commands", fc=G, ec=E, fs=7.5)
box(ax, 5.4, 3.8, 1.8, 1.3, "VERIFYING\nboot_state 1\nimage CRC, 10 s", fs=7.6)
box(ax, 8.0, 3.8, 1.9, 1.3, "APPLICATION\nboot_state 2\nsw_image 1, APID 1\nmode NOMINAL", fs=7.5)
box(ax, 5.4, 1.9, 1.8, 1.0, "BOOT FAILED\nboot_state 3", fc=G, ec=E, fs=7.6)
box(ax, 8.0, 0.9, 1.9, 1.3, "LOCKED IN\nBOOT LOADER\n3rd consecutive\nwatchdog reset", fc=G, ec=E, fs=7.4)
arrow(ax, (1.7, 4.45), (2.3, 4.45)); ax.text(2.0, 4.6, "0x0051", fontsize=7, ha="center", color=gr)
arrow(ax, (4.6, 4.45), (5.4, 4.45)); ax.text(5.0, 3.35, "OBC_BOOT_APP,\nor auto-boot\nafter a reboot", fontsize=6.8, ha="center", color=gr)
arrow(ax, (7.2, 4.45), (8.0, 4.45)); ax.text(7.6, 3.35, "CRC good\n0x0310,\n0x0052", fontsize=6.8, ha="center", color=gr)
arrow(ax, (6.3, 3.8), (6.3, 2.9)); ax.text(6.2, 3.25, "CRC bad\n0x0305", fontsize=6.8, ha="right", color=gr)
arrow(ax, (5.4, 2.4), (4.0, 3.8), ls="--"); ax.text(3.9, 2.75, "ground: patch\nimage, retry", fontsize=6.8, ha="center", color=gr)
ax.add_patch(FancyArrowPatch((8.95, 5.1), (3.45, 5.1), connectionstyle="arc3,rad=0.28", arrowstyle="-|>", mutation_scale=10, color=gr, lw=1.1))
ax.text(6.2, 6.2, "OBC_REBOOT, exception, or watchdog timeout (30 s config, 10 s manual) with count < 3: 0x0303, 0x0054", fontsize=6.8, ha="center", color=gr)
arrow(ax, (8.95, 3.8), (8.95, 2.2)); ax.text(9.05, 2.9, "3rd watchdog\nreset", fontsize=6.8, color=gr)
ax.plot([8.0, 3.0], [1.4, 1.4], color=gr, lw=1.1, ls="--")
arrow(ax, (3.0, 1.4), (3.0, 3.8), ls="--"); ax.text(3.1, 1.0, "ground: diagnose, then OBC_BOOT_APP (no auto-boot from this state)", fontsize=6.8, color=gr)
save(fig, "fig_s7_04_4_boot")
