#!/usr/bin/env python3
"""Fig 7.1 -- preload scatter band of an M3 bolt against installation torque."""
import numpy as np
from _style_ch05_08 import plt, C, data, save

d = data("ch07_joints")
As, sy = d["M3"]["As"], 880e6
T = np.linspace(0.2, 2.0, 50)
fig, ax = plt.subplots(figsize=(6.0, 3.6))
Pn = T / (0.20 * 3e-3)
ax.fill_between(T, T / (0.25 * 3e-3), T / (0.15 * 3e-3), color=C["sky"], alpha=0.35, lw=0, label="nut factor K = 0.15 to 0.25")
ax.fill_between(T, 0.65 * Pn, 1.35 * Pn, color=C["blue"], alpha=0.25, lw=0, label="K = 0.20 with $\\Gamma$ = ±35 % (NASA-STD-5020B)")
ax.plot(T, Pn, color=C["blue"], lw=1.5, label="nominal, K = 0.20")
ax.axhline(As * sy, color=C["red"], ls="--", lw=1); ax.text(0.25, As * sy + 70, f"bolt yield load {As*sy:.0f} N (A286, typical)", fontsize=7.5, color=C["red"])
ax.axvline(1.2, color=C["grey"], ls=":", lw=1); ax.text(1.22, 300, "1.2 N m\n(WE 7.1)", fontsize=7.5, color=C["grey"])
ax.set_xlabel("installation torque (N m)"); ax.set_ylabel("preload (N)")
ax.set_ylim(0, 5200); ax.legend(loc="upper left", fontsize=7.5)
save(fig, "fig_s1_07_1_preload")
