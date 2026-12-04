#!/usr/bin/env python3
"""Figure 15.3: three test configurations for EOSAT-1 flight software: software-in-the-loop on
a host, processor-in-the-loop on an emulator, and hardware-in-the-loop on the flatsat. Simulator
ports from mission.yaml (TC 8001, TM 8002). Drawn from first principles."""
from _s7fig import plt, box, arrow, COLORS, save
fig, ax = plt.subplots(figsize=(10, 5.4)); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
rows = [("SIL (host)", "flight software built\nfor Linux (F Prime / cFS)", "fswlab bridge\nTCP 8001 / 8002", 4.4),
        ("PIL (emulator)", "flight binary for the\ntarget CPU in an emulator", "emulated UART/CAN\nmapped to sockets", 2.6),
        ("HIL (flatsat)", "flight binary on the\nengineering-model OBC", "CAN and RF EGSE\ninterfaces", 0.8)]
for name, fsw, link, y in rows:
    ax.text(0.15, y + 0.45, name, fontsize=9, weight="bold", color=COLORS["accent"])
    box(ax, 1.7, y, 2.4, 1.0, fsw, fc=COLORS["band"], fs=7.8)
    box(ax, 4.6, y, 2.0, 1.0, link, fc="white", fs=7.8)
    box(ax, 7.1, y, 2.7, 1.0, "EOSAT-1 simulator: dynamics,\nsubsystem models, MCS,\nprocedures as test cases", fc=COLORS["band_2"], ec=COLORS["accent_2"], fs=7.5)
    arrow(ax, (4.1, y + 0.5), (4.6, y + 0.5), both=True); arrow(ax, (6.6, y + 0.5), (7.1, y + 0.5), both=True)
ax.text(5.0, 5.75, "fidelity of timing and hardware interfaces rises downwards; cost and set-up time rise with it",
        ha="center", fontsize=8.2, color=COLORS["grey"])
save(fig, "fig_s7_15_3_sil")
