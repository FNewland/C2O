#!/usr/bin/env python3
"""Figure 9.1: EOSAT-1 FDIR hierarchy with the mechanism that implements each level.
Data: manual/08_fdir.md §2.1 (levels, response times), subsystems/fdir.yaml,
monitoring/s12_definitions.yaml, monitoring/s19_rules.yaml, obcp/02_safe_mode_entry.yaml."""
from _s7fig import plt, box, arrow, COLORS, save
fig, ax = plt.subplots(figsize=(10, 5.4)); ax.set_xlim(0, 10); ax.set_ylim(0, 5.6); ax.axis("off")
rows = [
    ("Level 3  Ground", "minutes to hours", "Flight control team: contingency cards,\nOBCP activation TC(18,3), patches", COLORS["band_2"], COLORS["accent_2"]),
    ("Level 2  System", "10-60 s", "OBC FDIR application: S12 (41 monitors) -> S5 -> S19 (30 rules),\nthreshold rules (fdir.yaml), safe-mode sequence, OBCP 2", COLORS["band"], COLORS["accent"]),
    ("Level 1  Subsystem", "1-10 s", "Subsystem software: heater thermostats, bus-voltage load shed,\nAOCS mode logic, transponder command-loss timer", COLORS["band"], COLORS["accent"]),
    ("Level 0  Unit", "< 1 s", "Hardware: PCDU over-current trips, EDAC correction,\nwatchdog timers (software 30 s, FPGA 60 s [E-5])", "white", COLORS["grey"]),
]
y = 4.3
for name, t, mech, fc, ec in rows:
    box(ax, 0.2, y, 2.3, 0.95, name, fc=fc, ec=ec, weight="semibold", fs=9)
    box(ax, 2.7, y, 1.5, 0.95, t, fc="white", ec=ec, fs=8.5)
    box(ax, 4.4, y, 5.4, 0.95, mech, fc="white", ec=ec, fs=8)
    y -= 1.25
for yy in (4.3, 3.05, 1.8):
    arrow(ax, (1.35, yy - 0.3), (1.35, yy), color=COLORS["accent_2"])
ax.text(0.05, 0.05, "Escalation runs upward when a level cannot contain the fault; recovery to nominal is commanded from level 3.",
        fontsize=8, color=COLORS["grey"])
save(fig, "fig_s7_09_1_hierarchy")
