#!/usr/bin/env python3
"""Figure 4.2: layered architecture of NASA cFS, redrawn from the descriptions in the cFS bundle
repository (CFS), the OSAL repository (OSAL), the GSFC capability page (CFS-ETD) and CFS-TRAIN.
App names are those of the cFS bundle and app repositories."""
from _s7fig import plt, box, COLORS, save
fig, ax = plt.subplots(figsize=(10, 5.2)); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
apps = ["CI", "TO", "SCH", "HK", "HS", "LC", "SC", "MM", "CS", "DS", "FM", "CF", "MD", "mission\napps"]
w = 9.6 / len(apps)
for i, a in enumerate(apps):
    box(ax, 0.2 + i * w + 0.03, 4.55, w - 0.06, 0.8, a, fc=COLORS["band_2"] if a.startswith("mission") else "white", ec=COLORS["accent_2"] if a.startswith("mission") else None, fs=7.6)
ax.text(5.0, 5.6, "Application layer: reusable apps and mission apps, each a separate component", ha="center", fontsize=8.5, color=COLORS["accent"], weight="semibold")
ax.add_patch(plt.Rectangle((0.2, 3.75), 9.6, 0.5, fc=COLORS["accent"], ec="none"))
ax.text(5.0, 4.0, "cFE software bus: publish / subscribe messages identified by message ID", ha="center", va="center", fontsize=8.5, color="white")
for i, (n, t) in enumerate([("ES", "executive services\n(start-up, apps,\nreset logs)"), ("EVS", "event services"), ("TIME", "time services"), ("TBL", "table services"), ("SB", "bus management")]):
    box(ax, 0.2 + i * 1.92 + 0.03, 2.45, 1.86, 1.0, f"{n}\n{t}", fs=7.4)
ax.text(9.8, 3.53, "core Flight Executive (cFE)", ha="right", fontsize=7.5, color=COLORS["grey"])
box(ax, 0.2, 1.35, 4.7, 0.9, "OSAL: operating system abstraction\n(tasks, queues, semaphores, timers, file system)", fc="white", fs=7.8)
box(ax, 5.1, 1.35, 4.7, 0.9, "PSP: platform support package\n(start-up, memory, watchdog, exceptions)", fc="white", fs=7.8)
box(ax, 0.2, 0.2, 9.6, 0.85, "Operating system and hardware: Linux, RTEMS, VxWorks, QNX (CFS-ETD) on the target processor", fc=COLORS["band"], fs=8)
save(fig, "fig_s7_04_2_cfs")
