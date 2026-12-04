#!/usr/bin/env python3
"""Fig 8.1 -- SDOF base-excitation transmissibility for Q = 5, 10 and 25."""
import numpy as np
from _style_ch05_08 import plt, C, data, save

d = data("ch08_dynamics")["8A"]
r = np.geomspace(0.1, 10, 2000)
fig, ax = plt.subplots(figsize=(6.0, 3.6))
for Q, col in ((5, C["green"]), (10, C["blue"]), (25, C["orange"])):
    z = 1 / (2 * Q)
    T = np.sqrt((1 + (2 * z * r) ** 2) / ((1 - r ** 2) ** 2 + (2 * z * r) ** 2))
    ax.loglog(r, T, color=col, lw=1.6, label=f"Q = {Q} (peak {d[str(Q)]['T_peak']:.2f})")
ax.axhline(1, color=C["grey"], lw=0.6); ax.axvline(np.sqrt(2), color=C["grey"], lw=0.6, ls=":")
ax.text(1.5, 0.2, "isolation above\n$f/f_n = \\sqrt{2}$", fontsize=7.5, color=C["grey"])
ax.set_xlabel("frequency ratio $f/f_n$"); ax.set_ylabel("transmissibility |T|")
ax.legend(fontsize=7.5, loc="lower left")
save(fig, "fig_s1_08_1_transmissibility")
