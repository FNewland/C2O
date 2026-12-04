#!/usr/bin/env python3
"""Fig 8.1 -- hierarchy of radiation and fault protection for the EOSAT-1 OBC, from device to ground,
with the response time and the EOSAT-1 telemetry each level produces."""
from s6_ch05_08_style import apply, save, C
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

apply()
rows = [
    ("Device", "rad-hard process, SEL-immune parts, on-chip EDAC", "ns", "none (invisible)"),
    ("Circuit", "EDAC on every read; TMR voters; SET filters", "ns – µs", "mem_errors 0x031E, seu_count 0x0319"),
    ("Board", "background scrub; latch-up current limit and power cycle", "ms – min", "scrub_progress 0x031A, SCRUB_COMPLETE"),
    ("Unit", "hardware watchdog; reboot to bootloader; image CRC fallback", "30 s + 10 s + 10 s", "reboot_count 0x030A, last_reboot_cause 0x0316, boot_state 0x0A15"),
    ("Subsystem", "cold-redundant OBC-B; CAN-A/CAN-B selection", "s – min", "active_obc 0x030C, active_bus 0x030E, bus_a/b_status"),
    ("Spacecraft", "FDIR rules: OBC > 65 °C, reboot_count > 4, CAN loss → safe / emergency", "s", "S5 events, obc_mode 0x0300"),
    ("Ground", "memory check and patch, unit switch, counter clear, anomaly review", "next pass (≤ 79 min)", "operator decision, cards CTG-010/011/017/021"),
]
fig, ax = plt.subplots(figsize=(8.2, 4.4)); ax.axis("off")
ax.set_xlim(0, 12); ax.set_ylim(0, len(rows) + 1)
cols = [C["sky"], C["blue"], C["green"], C["orange"], C["purple"], C["red"], C["grey"]]
for i, (lev, what, tm, tmy) in enumerate(rows):
    y = len(rows) - i
    w = 2.0 + 0.0
    ax.add_patch(FancyBboxPatch((0.05, y - 0.42), 1.4, 0.8, boxstyle="round,pad=0.02", fc=cols[i], ec="none", alpha=0.85))
    ax.text(0.75, y, lev, ha="center", va="center", fontsize=8.5, color="white", weight="bold")
    ax.text(1.6, y + 0.12, what, fontsize=7.6, va="center")
    ax.text(1.6, y - 0.2, f"telemetry: {tmy}", fontsize=6.8, va="center", color=C["grey"])
    ax.text(11.95, y, tm, fontsize=7.6, ha="right", va="center")
ax.text(11.95, len(rows) + 0.7, "response time", ha="right", fontsize=8, weight="bold")
ax.annotate("", xy=(0.02, 0.5), xytext=(0.02, len(rows) + 0.5), arrowprops=dict(arrowstyle="->", color=C["ink"], lw=0.8))
save(fig, "fig_S6_08_1_hierarchy")
