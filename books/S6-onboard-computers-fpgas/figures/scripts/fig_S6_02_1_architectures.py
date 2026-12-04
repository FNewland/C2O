"""Figure 2.1: centralised, federated and integrated (partitioned SoC) avionics architectures."""
from _s6style_ch01_04 import *
import matplotlib.pyplot as plt

style()
fig, axs = plt.subplots(1, 3, figsize=(7.6, 3.4))
for ax in axs:
    ax.set_xlim(0, 4); ax.set_ylim(0, 5); ax.axis("off")
# (a) centralised
ax = axs[0]
ax.set_title("(a) Centralised", fontsize=9, color=INK)
box(ax, 1.0, 3.3, 2.0, 1.0, "OBC\n(all algorithms)", fs=7.5)
for i, s in enumerate(["sensor", "sensor", "actuator", "actuator"]):
    x = 0.1 + i * 0.98
    box(ax, x, 0.4, 0.85, 0.65, s, fc="white", ec=GREY, fs=6.5)
    ax.plot([x + 0.42, x + 0.42, 2.0], [1.05, 1.9, 3.3], color=BLUE, lw=0.9)
ax.text(2.0, 2.15, "point-to-point\nharness", ha="center", fontsize=6.5, color=BLUE)
# (b) federated
ax = axs[1]
ax.set_title("(b) Federated (intelligent units)", fontsize=9, color=INK)
box(ax, 1.1, 3.5, 1.8, 0.9, "OBC\n(supervision)", fs=7.5)
ax.plot([0.2, 3.8], [2.6, 2.6], color=GREEN, lw=2)
ax.text(3.8, 2.75, "bus", ha="right", fontsize=6.5, color=GREEN)
ax.plot([2.0, 2.0], [3.5, 2.6], color=GREEN, lw=1)
for i, s in enumerate(["EPS\nµC", "AOCS\nµC", "TT&C\nµC", "PL\nµC"]):
    x = 0.15 + i * 0.95
    box(ax, x, 1.2, 0.8, 0.8, s, fc=LIGHT3, ec=GREEN, fs=6.5)
    ax.plot([x + 0.4, x + 0.4], [2.0, 2.6], color=GREEN, lw=1)
    ax.plot([x + 0.4, x + 0.4], [1.2, 0.7], color=GREY, lw=0.8)
    box(ax, x + 0.1, 0.25, 0.6, 0.45, "I/O", fc="white", ec=GREY, fs=6)
# (c) integrated / partitioned
ax = axs[2]
ax.set_title("(c) Integrated (partitioned SoC)", fontsize=9, color=INK)
box(ax, 0.3, 2.4, 3.4, 2.2, "", fc=LIGHT, ec=BLUE)
ax.text(2.0, 4.35, "multicore SoC + hypervisor", ha="center", fontsize=7)
for i, s in enumerate(["AOCS", "OBDH", "PL\nproc."]):
    box(ax, 0.45 + i * 1.1, 2.6, 0.95, 1.4, s, fc="white", ec=PURPLE, fs=7, ls="--")
ax.text(2.0, 2.0, "partitions share CPU,\nmemory and buses", ha="center", fontsize=6.5, color=PURPLE)
ax.plot([0.3, 3.7], [1.0, 1.0], color=GREEN, lw=2)
ax.plot([2.0, 2.0], [2.4, 1.0], color=GREEN, lw=1)
for i in range(4):
    x = 0.3 + i * 0.9
    box(ax, x, 0.2, 0.7, 0.45, "I/O", fc="white", ec=GREY, fs=6)
    ax.plot([x + 0.35, x + 0.35], [0.65, 1.0], color=GREEN, lw=1)
fig.tight_layout()
save(fig, "fig_S6_02_1_architectures")
