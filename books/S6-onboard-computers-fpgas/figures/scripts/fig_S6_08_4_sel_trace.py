#!/usr/bin/env python3
"""Fig 8.4 -- schematic current on the SDRAM supply rail: soft-start in-rush with detection blanked,
nominal operation, a latch-up step, detection and switch-off, off time, restart. Values from
analysis/ch08_mitigation.py [ASSUMPTIONS stated in Chapter 8]."""
import numpy as np
from s6_ch05_08_style import apply, save, C
import matplotlib.pyplot as plt

apply()
t = np.linspace(0, 40, 4000)  # ms
I = np.zeros_like(t)
I[(t >= 1) & (t < 2)] = 255; I[(t >= 2) & (t < 12)] = 100
I[(t >= 12) & (t < 12.015)] = 320
I[(t >= 32) & (t < 33)] = 255; I[t >= 33] = 100
fig, ax = plt.subplots(figsize=(6.6, 3.2))
ax.plot(t, I, color=C["blue"], lw=1.5, drawstyle="steps-post")
ax.axhline(200, color=C["red"], lw=0.9, ls="--"); ax.text(14, 210, "trip threshold 200 mA", fontsize=8, color=C["red"])
ax.axhspan(70, 130, color=C["band"], lw=0); ax.text(3.5, 58, "normal range ±30 %", fontsize=7.5, color=C["grey"])
for a, b in ((1, 3), (32, 34)):
    ax.axvspan(a, b, color=C["yellow"], alpha=0.35, lw=0)
ax.text(1.1, 300, "detection\nblanked", fontsize=7.5)
ax.annotate("latch-up: +200 mA or more;\ndetected and switched off in 15 µs", (12, 320), xytext=(13.5, 285), fontsize=7.5,
            arrowprops=dict(arrowstyle="-", color=C["grey"], lw=0.6))
ax.annotate("rail off 20 ms\n(decays to 0.5 V in 8.9 ms)", (22, 0), xytext=(17, 140), fontsize=7.5)
ax.set_xlabel("Time (ms, schematic)"); ax.set_ylabel("SDRAM rail current (mA)")
ax.set_xlim(0, 40); ax.set_ylim(-10, 360)
save(fig, "fig_S6_08_4_sel_trace")
