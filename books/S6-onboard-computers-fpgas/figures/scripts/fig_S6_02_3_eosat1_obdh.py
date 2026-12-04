"""Figure 2.3: EOSAT-1 OBDH block diagram: cold-redundant OBC-A/B, selection logic,
dual CAN bus with isolation, watchdog, and the unswitchable obc power line
(manual 04 §2, §3.6; obdh_basic.py; eps.yaml)."""
from _s6style_ch01_04 import *

style()
fig, ax = canvas(7.4, 4.4, (0, 10), (0, 6))
box(ax, 0.2, 4.6, 2.2, 1.0, "EPS PDM\nline 0 'obc'\n(always on)", fc=LIGHT2, ec=ORANGE, fs=7.5)
box(ax, 2.9, 4.6, 3.7, 1.0, "Unit selection and power switching\nOBC_SWITCH_UNIT; active_obc 0x030C", fc="#fff8e1", ec=GOLD, fs=6.9)
arrow(ax, (2.4, 5.1), (2.9, 5.1), color=ORANGE)
box(ax, 2.6, 2.3, 1.9, 1.7, "OBC-A\nLEON3-FT\nSDRAM + EDAC\nboot PROM, flash", fs=7.2)
box(ax, 4.6, 2.3, 1.9, 1.7, "OBC-B\n(cold standby)\nidentical", fc="white", ec=BLUE, fs=7.2, ls="--")
arrow(ax, (3.9, 4.6), (3.55, 4.0), color=ORANGE)
arrow(ax, (5.1, 4.6), (5.55, 4.0), color=ORANGE, ls="--")
box(ax, 7.0, 3.0, 2.6, 1.0, "Hardware watchdog\n30 s (config) / 10 s (manual)", fc="white", ec=GREY, fs=7.2)
arrow(ax, (6.5, 3.5), (7.0, 3.5), color=GREY, both=True)
ax.text(6.75, 3.15, "kick /\nreset", ha="center", fontsize=6.5, color=GREY)
box(ax, 7.0, 4.6, 2.6, 1.0, "TT&C: TC decoder,\nTM, UHF beacon", fc=LIGHT4, ec=PURPLE, fs=7.2)
arrow(ax, (6.5, 3.85), (7.0, 4.75), color=PURPLE, both=True)
# CAN interface and isolation
box(ax, 2.7, 1.15, 3.9, 0.75, "CAN interfaces and bus isolation\nOBC_SELECT_BUS; active_bus 0x030E", fc=LIGHT3, ec=GREEN, fs=6.9)
ax.plot([3.55, 3.55], [2.3, 1.85], color=GREEN); ax.plot([5.55, 5.55], [2.3, 1.85], color=GREEN, ls="--")
ax.plot([0.3, 9.7], [0.75, 0.75], color=GREEN, lw=2.2)
ax.plot([0.3, 9.7], [0.45, 0.45], color=GREEN, lw=2.2, ls=(0, (4, 2)))
ax.text(9.7, 0.88, "CAN-A (active_bus 0)", ha="right", fontsize=6.8, color=GREEN)
ax.text(9.7, 0.12, "CAN-B (active_bus 1)", ha="right", fontsize=6.8, color=GREEN)
ax.plot([4.0, 4.0], [1.15, 0.75], color=GREEN); ax.plot([5.0, 5.0], [1.15, 0.45], color=GREEN)
for x, s in zip((0.4, 1.4, 6.9, 7.9, 8.9), ("EPS", "AOCS", "TCS", "PL", "PROP")):
    ax.plot([x + 0.35, x + 0.35], [0.45, 1.5], color=GREEN, lw=0.8)
    box(ax, x, 1.5, 0.7, 0.45, s, fc=LIGHT3, ec=GREEN, fs=6.5)
ax.text(0.2, 3.3, "Single points of failure\nshared by A and B:\n- PDM line 0\n- selection logic\n- watchdog (if shared)", fontsize=6.8, color=ORANGE, va="center")
save(fig, "fig_S6_02_3_eosat1_obdh")
