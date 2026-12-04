"""Fig 8.1 Safe-to-mate set-up with a break-out box (schematic, no data)."""
import matplotlib.pyplot as plt
from _v1b_style import apply, save, box, arrow, INK, BLUE, ORANGE, GREEN, GREY, BAND, BAND2
apply()
fig, ax = plt.subplots(figsize=(7.2, 4.0)); ax.set_xlim(0, 12); ax.set_ylim(0, 7.2); ax.axis("off")
box(ax, 0.3, 2.2, 2.4, 1.8, "Harness side\n(EPS/PDU output\nconnector J7)", fc=BAND, fs=7.5)
box(ax, 4.4, 1.9, 3.0, 2.4, "", fc=BAND2)
ax.text(5.9, 3.95, "Break-out box", ha="center", fontsize=8, weight="bold")
for i in range(6):
    ax.plot([4.8 + i * 0.45], [3.05], "o", ms=6, mfc="white", mec=INK)
ax.text(5.9, 2.25, "every pin brought out\nto a test jack", ha="center", fontsize=6.8)
box(ax, 9.2, 2.2, 2.5, 1.8, "Unit side\n(S-band radio\nconnector P1)\nNOT mated", fc="white", fs=7.5, ec=ORANGE, lw=1.3)
arrow(ax, 2.7, 3.1, 4.4, 3.1, style="-"); ax.text(3.55, 3.25, "mated", ha="center", fontsize=7)
ax.plot([7.4, 9.2], [3.1, 3.1], color=GREY, ls=(0, (3, 3))); ax.text(8.3, 3.25, "open until\nchecks pass", ha="center", fontsize=7, color=GREY)
box(ax, 4.0, 0.2, 3.8, 1.2, "DMM / insulation tester / scope\n(calibrated, serial no. logged)", fs=7)
arrow(ax, 5.9, 1.4, 5.9, 1.9)
steps = ["1  Unpowered: pin-to-pin resistance, pin-to-chassis\n    isolation, no shorts on returns",
         "2  Powered, unit not mated: voltage on each power pin,\n    no voltage on signal and spare pins, polarity",
         "3  Current-limited supply; then mate, power, read\n    current against the predicted step"]
for i, s in enumerate(steps):
    ax.text(0.3 + (i % 2) * 6.0, 7.1 - (i // 2) * 0.75, s, fontsize=7, va="top")
save(fig, "fig_v1_08_1_safe_to_mate")
