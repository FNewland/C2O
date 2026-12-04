#!/usr/bin/env python3
"""Figure 4.3: F Prime topology for a reduced EOSAT-1: rate groups, command and telemetry paths, health.
Component names from the F Prime user manual (FPRIME-UM, fetched 2026-12-01); mission components named
for EOSAT-1 functions. Ports drawn as arrows; not an exhaustive topology."""
from _s7fig import plt, box, arrow, COLORS, save
fig, ax = plt.subplots(figsize=(10, 5.6)); ax.set_xlim(0, 10); ax.set_ylim(0, 6.2); ax.axis("off")
G = COLORS["band_2"]; E = COLORS["accent_2"]
box(ax, 0.2, 5.0, 1.8, 0.8, "Ground link\nTcDeframer /\nTmFramer", fc="white", fs=7.4)
box(ax, 2.5, 5.0, 1.8, 0.8, "CmdDispatcher", fs=8)
box(ax, 4.8, 5.0, 1.8, 0.8, "CmdSequencer\n(S11, S18 roles)", fs=7.6)
box(ax, 7.6, 5.0, 2.2, 0.8, "EventManager\nTlmPacketizer", fs=7.8)
box(ax, 0.2, 3.3, 1.8, 0.8, "LinuxTimer or\nRTEMS clock tick", fc="white", fs=7.4)
box(ax, 2.5, 3.3, 1.8, 0.8, "RateGroupDriver\n(2 Hz base)", fs=7.6)
for i, (n, t) in enumerate([("ActiveRateGroup A", "0.5 s"), ("ActiveRateGroup 1", "1 s"), ("ActiveRateGroup S", "10 s")]):
    box(ax, 4.8, 3.9 - i * 0.85, 2.1, 0.68, f"{n}\n{t}", fs=7.2)
for i, n in enumerate(["AocsControl", "EpsManager", "Monitor (S12-like)", "TcsHeaters"]):
    box(ax, 7.6, 3.9 - i * 0.85, 2.2, 0.68, n, fc=G, ec=E, fs=7.6)
box(ax, 2.5, 0.4, 1.8, 0.8, "Health\n(ping, watchdog)", fs=7.6)
box(ax, 4.8, 0.4, 1.8, 0.8, "PrmDb\n(S20 role)", fs=7.6)
box(ax, 0.2, 0.4, 1.8, 0.8, "Hardware\nwatchdog", fc="white", fs=7.6)
arrow(ax, (2.0, 5.4), (2.5, 5.4), both=True)
arrow(ax, (4.3, 5.4), (4.8, 5.4), both=True)
arrow(ax, (6.6, 5.55), (7.6, 5.55))
ax.text(7.1, 5.62, "events, TM", ha="center", fontsize=7, color=COLORS["grey"])
arrow(ax, (2.0, 3.7), (2.5, 3.7))
arrow(ax, (4.3, 3.7), (4.8, 4.2)); arrow(ax, (4.3, 3.7), (4.8, 3.4)); arrow(ax, (4.3, 3.7), (4.8, 2.55))
arrow(ax, (6.9, 4.24), (7.6, 4.24)); arrow(ax, (6.9, 3.39), (7.6, 3.39)); arrow(ax, (6.9, 3.39), (7.6, 2.54)); arrow(ax, (6.9, 2.54), (7.6, 1.69))
ax.text(7.25, 4.55, "run()", fontsize=7, color=COLORS["grey"], ha="center")
arrow(ax, (3.4, 5.0), (3.4, 4.1)); ax.text(3.5, 4.5, "commands to\ncomponents", fontsize=7, color=COLORS["grey"])
arrow(ax, (2.5, 0.8), (2.0, 0.8)); ax.text(2.25, 0.95, "kick", fontsize=7, ha="center", color=COLORS["grey"])
arrow(ax, (3.4, 1.2), (5.85, 2.21), ls="--"); ax.text(4.75, 1.3, "ping / reply to every\nactive component", fontsize=7, color=COLORS["grey"])
save(fig, "fig_s7_04_3_fprime")
