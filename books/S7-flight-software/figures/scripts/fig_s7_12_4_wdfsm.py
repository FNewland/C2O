#!/usr/bin/env python3
"""Figure 12.4: state machine of the independent FPGA watchdog (extension E-1, E-5): 60 s
timeout in 1 ms steps, alternating kick key, reset pulse, unit switch after three resets.
States and transitions as in the VHDL listing of analysis/ch12_reference_check.py (VHDL_WD)."""
from _s7fig import plt, box, arrow, COLORS, save
fig, ax = plt.subplots(figsize=(10, 4.8)); ax.set_xlim(0, 10); ax.set_ylim(0, 4.8); ax.axis("off")
st = {"ARMED": (3.0, 3.0), "RESET_PULSE": (6.6, 3.0), "SWITCH": (6.6, 0.6), "HOLD": (3.0, 0.6)}
for k, (x, y) in st.items():
    box(ax, x, y, 2.2, 0.9, k, weight="semibold", fs=9,
        fc=COLORS["band_2"] if k in ("RESET_PULSE", "SWITCH") else COLORS["band"])
box(ax, 0.2, 3.0, 1.9, 0.9, "power-on\nreset (por)", fc="white", fs=8.5)
arrow(ax, (2.1, 3.45), (3.0, 3.45))
ax.annotate("", xy=(3.5, 3.9), xytext=(4.7, 3.9), arrowprops=dict(arrowstyle="-|>", connectionstyle="arc3,rad=0.9", color=COLORS["grey"]))
ax.text(4.1, 4.45, "kick with expected key: ms := 0, key := not key", fontsize=7.6, ha="center", color=COLORS["grey"])
arrow(ax, (5.2, 3.6), (6.6, 3.6))
ax.text(5.9, 3.7, "ms = 60 000\nor wrong key", fontsize=7.4, ha="center", color=COLORS["grey"], va="bottom")
ax.annotate("", xy=(5.2, 3.15), xytext=(6.6, 3.15), arrowprops=dict(arrowstyle="-|>", color=COLORS["accent_2"]))
ax.text(5.9, 2.65, "next clock:\nre-arm (n < 3)", fontsize=7.4, ha="center", color=COLORS["accent_2"])
arrow(ax, (4.9, 3.0), (6.8, 1.5))
ax.text(6.15, 2.0, "timeout with\nn + 1 = 3", fontsize=7.4, color=COLORS["grey"])
arrow(ax, (6.6, 1.05), (5.2, 1.05))
ax.text(5.9, 1.15, "next clock", fontsize=7.4, ha="center", color=COLORS["grey"])
ax.text(3.0, 0.15, "HOLD: switch_unit held high until a power-on reset", fontsize=7.6, color=COLORS["grey"])
ax.text(0.2, 1.4, "Outputs:\nobc_reset = 1 in RESET_PULSE, SWITCH\nswitch_unit = 1 in SWITCH, HOLD\n\n1 ms prescaler: 15 bits\nms counter: 16 bits", fontsize=7.8)
save(fig, "fig_s7_12_4_wdfsm")
