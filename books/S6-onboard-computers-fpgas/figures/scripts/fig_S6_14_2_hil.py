"""Figure 14.2: hardware-in-the-loop architecture with the EOSAT-1 simulator as the environment:
the OBC under test on its real buses, an interface computer that converts between the simulator's
parameter exchange and electrical interfaces, and the mission control system on the ground side."""
from s6_ch12_14_style import apply, box, arrow, save, C
import matplotlib.pyplot as plt
apply()
fig, ax = plt.subplots(figsize=(7.4, 3.6)); ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
box(ax, 0.2, 2.9, 2.6, 1.6, "EOSAT-1 simulator\n(smo-simulator)\nEPS, AOCS, TCS, TT&C,\npayload models;\nFailureManager", fc=C["band"], fs=7)
box(ax, 3.6, 2.9, 2.6, 1.6, "Interface computer\n(real-time)\nCAN A/B nodes, RS-422,\nPPS generator, power\nline emulator", fc="white", ec=C["blue"], fs=7)
box(ax, 7.0, 2.9, 2.7, 1.6, "OBC under test\n(EM): GR712RC board\nflight software,\nhardware watchdog", fc="#fdf1e3", ec=C["orange"], fs=7)
box(ax, 0.2, 0.4, 2.6, 1.4, "Mission control system\n(smo-mcs): TC, TM,\nprocedures, limits", fc=C["band"], fs=7)
box(ax, 3.6, 0.4, 2.6, 1.4, "Test conductor scripts\nfault-injection plan,\nexpected responses,\npass/fail log", fc="white", fs=7)
box(ax, 7.0, 0.4, 2.7, 1.4, "Lab power supply,\ncurrent probe,\nlogic analyser,\nJTAG / debug UART", fc="white", fs=7)
arrow(ax, 2.8, 3.9, 3.6, 3.9); arrow(ax, 3.6, 3.5, 2.8, 3.5)
ax.text(3.2, 4.05, "sensor values", fontsize=6, ha="center"); ax.text(3.2, 3.2, "actuator cmds", fontsize=6, ha="center")
arrow(ax, 6.2, 3.9, 7.0, 3.9); arrow(ax, 7.0, 3.5, 6.2, 3.5)
ax.text(6.6, 4.05, "CAN frames", fontsize=6, ha="center"); ax.text(6.6, 3.2, "CAN, RS-422", fontsize=6, ha="center")
arrow(ax, 1.5, 1.8, 1.5, 2.9); arrow(ax, 1.9, 2.9, 1.9, 1.8)
ax.text(2.0, 2.3, "TC / TM\n(space link\nemulated)", fontsize=6)
arrow(ax, 4.9, 1.8, 4.9, 2.9); ax.text(5.0, 2.3, "inject", fontsize=6)
arrow(ax, 8.35, 1.8, 8.35, 2.9); ax.text(8.45, 2.3, "probe, power", fontsize=6)
save(fig, "fig_S6_14_2_hil")
