"""Figure 1.2: EOSAT-1 OBC context diagram (manual 04 §2, §3.6; eps.yaml; hk_structures.yaml)."""
from _s6style_ch01_04 import *

style()
fig, ax = canvas(7.4, 4.6, (0, 10), (0, 6.2))
# OBC pair
box(ax, 3.3, 2.5, 3.4, 1.5, "OBDH\nOBC-A (active)  |  OBC-B (cold)\nLEON3-FT, 80 MHz\n256 MB RAM, 2 GB flash", fc=LIGHT, ec=BLUE, fs=8, bold=False)
# CAN buses
ax.plot([0.6, 9.4], [1.6, 1.6], color=GREEN, lw=2.2)
ax.plot([0.6, 9.4], [1.35, 1.35], color=GREEN, lw=2.2, ls=(0, (4, 2)))
ax.text(9.45, 1.6, "CAN-A", va="center", fontsize=7.5, color=GREEN)
ax.text(9.45, 1.35, "CAN-B", va="center", fontsize=7.5, color=GREEN)
ax.plot([5.0, 5.0], [2.5, 1.35], color=GREEN, lw=1.4)
subs = ["EPS / PDU", "AOCS", "TCS", "TT&C", "Payload", "Propulsion", "GPS"]
xs = [0.7 + i * 1.27 for i in range(7)]
for x, s in zip(xs, subs):
    box(ax, x, 0.2, 1.1, 0.7, s, fc=LIGHT3, ec=GREEN, fs=7.5)
    ax.plot([x + 0.55, x + 0.55], [0.9, 1.6], color=GREEN, lw=1.0)
# power line
box(ax, 0.3, 3.0, 2.0, 0.9, "EPS PDM\nline 0 'obc'\n(unswitchable)", fc=LIGHT2, ec=ORANGE, fs=7.5)
arrow(ax, (2.3, 3.45), (3.3, 3.45), color=ORANGE)
ax.text(2.8, 2.75, "power\n(3 W board)", ha="center", fontsize=7, color=ORANGE)
# TT&C / ground
box(ax, 7.6, 4.6, 2.1, 1.0, "S-band TT&C and\nUHF beacon\n(SID 11, 30 s)", fc=LIGHT4, ec=PURPLE, fs=7.5)
arrow(ax, (6.7, 3.6), (7.6, 4.75), color=PURPLE, both=True)
ax.text(7.5, 3.75, "TC frames in,\nTM packets out", ha="left", fontsize=7, color=PURPLE)
box(ax, 7.0, 5.75, 1.6, 0.42, "Ground segment", fc="white", ec=GREY, fs=7.5)
arrow(ax, (8.0, 5.6), (7.8, 5.75), color=PURPLE, ls="--", both=True)
# payload data path
box(ax, 0.3, 4.6, 2.3, 1.0, "Imager + 20 GB\npayload memory\n(S13 transfer)", fc=LIGHT3, ec=GREEN, fs=7.5)
arrow(ax, (2.6, 4.8), (3.6, 4.0), color=GREEN, both=True)
ax.text(1.45, 4.25, "commands, product records", ha="center", fontsize=7, color=GREEN)
# time
box(ax, 3.9, 4.75, 2.2, 0.8, "TCXO 12 ppm\nGPS time discipline", fc="white", ec=GREY, fs=7.5)
arrow(ax, (5.0, 4.75), (5.0, 4.0), color=GREY)
ax.text(5.0, 6.05, "Figure 1.2  EOSAT-1 on-board computer in context", ha="center", fontsize=1, color="white")
save(fig, "fig_S6_01_2_obc_context")
