#!/usr/bin/env python3
"""Figure 3.2: one unit, hot parallel pair and cold-standby pair (d = 0, 0.1, 1) over 0-10
years, lambda = 1500 FIT (OBC planning rate). Analytic (ch03_rbd_eosat1.r_cold)."""
from d4_fig_common_ch01_04 import COLORS, SERIES, save, analysis
import matplotlib.pyplot as plt
import numpy as np

ch3 = analysis("ch03_rbd_eosat1")
f = ch3.FIT["obc"]
y = np.linspace(0, 10, 400); t = y * ch3.HPY
one = np.exp(-ch3.lam(f) * t)
fig, ax = plt.subplots(figsize=(7.8, 4.4))
ax.plot(y, one, color=COLORS["grey"], lw=1.6, label="single unit")
ax.plot(y, 1 - (1 - one) ** 2, color=SERIES[0], lw=1.6, ls="--", label="hot parallel pair")
for d, c, ls in ((0.0, SERIES[1], "-"), (0.1, SERIES[2], "-"), (1.0, SERIES[3], ":")):
    ax.plot(y, [ch3.r_cold(f, x, d=d) for x in t], color=c, lw=1.6, ls=ls, label=f"cold pair, d = {d:g}")
ax.axvline(3, color=COLORS["grey_light"], lw=0.8)
ax.text(3.08, 0.885, "3 y", fontsize=8, color=COLORS["grey"])
ax.set_xlim(0, 10); ax.set_ylim(0.85, 1.003)
ax.set_xlabel("mission time (years)"); ax.set_ylabel("reliability R(t)")
ax.legend(fontsize=8, frameon=False, loc="lower left"); ax.grid(alpha=0.3)
ax.text(5.5, 0.995, "d = 1 coincides with hot parallel", fontsize=7.5, color=SERIES[3])
save(fig, "fig_d4_03_2_standby")
