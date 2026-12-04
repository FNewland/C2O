#!/usr/bin/env python3
"""Fig 6.3 -- schematic I2C lock-up and bus-clear: a slave holds SDA low after a reset mid-byte; the
master toggles SCL until SDA is released (at most nine clocks) and then issues STOP."""
from s6_ch05_08_style import apply, save, C
import matplotlib.pyplot as plt

apply()
release_after = 6           # slave was interrupted with 6 bits of its byte still to shift out (example)
T = 1.0
scl_x, scl_y, sda_x, sda_y = [0], [1], [0], [0]
t = 0.5
for k in range(release_after + 1):
    scl_x += [t, t, t + T / 2, t + T / 2]; scl_y += [1, 0, 0, 1]
    t += T
    if k + 1 == release_after: t_rel = t - T / 2 + 0.1
scl_x.append(t + 1.5); scl_y.append(1)
t_stop = t + 0.3
sda_x = [0, t_rel, t_rel, t_stop - 0.6, t_stop - 0.6, t_stop, t_stop, t + 1.5]
sda_y = [0, 0, 1, 1, 0, 0, 1, 1]
fig, axs = plt.subplots(2, 1, figsize=(6.6, 2.6), sharex=True)
axs[0].plot(scl_x, scl_y, color=C["blue"], lw=1.5); axs[0].set_ylabel("SCL", rotation=0, ha="right")
axs[1].plot(sda_x, sda_y, color=C["red"], lw=1.5); axs[1].set_ylabel("SDA", rotation=0, ha="right")
for ax in axs:
    ax.set_ylim(-0.3, 1.5); ax.set_yticks([]); ax.spines["left"].set_visible(False)
axs[1].annotate("slave holds SDA low", (0.3, 0.05), xytext=(0.3, 0.6), fontsize=8)
axs[1].annotate("released after the slave's\nremaining bits are clocked out", (t_rel, 1), xytext=(t_rel + 0.3, 0.25), fontsize=8,
                arrowprops=dict(arrowstyle="-", color=C["grey"], lw=0.6))
axs[1].annotate("STOP", (t_stop, 1), xytext=(t_stop + 0.2, 1.15), fontsize=8)
axs[0].text(0.5, 1.2, "master toggles SCL until SDA is released (at most nine clocks)", fontsize=8)
axs[1].set_xticks([]); axs[1].set_xlabel("Time (clock periods, schematic)")
save(fig, "fig_S6_06_3_i2c_recovery")
