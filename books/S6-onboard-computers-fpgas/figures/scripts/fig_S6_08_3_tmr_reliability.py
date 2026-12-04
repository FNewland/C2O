#!/usr/bin/env python3
"""Fig 8.3 -- reliability of a simplex module and of TMR (perfect voter, 100 FIT voter, 5 % common
cause) against mission time, lambda = 2000 FIT [ASSUMPTION as Ch 2 WE2.1]; crossover at ln2/lambda."""
import numpy as np
from s6_ch05_08_style import apply, save, C
import matplotlib.pyplot as plt

apply()
lam, lv = 2000e-9, 100e-9
t = np.linspace(0, 60, 400) * 8766
R = np.exp(-lam * t); Rt = 3 * R**2 - 2 * R**3
Ri = np.exp(-0.95 * lam * t); Rb = (3 * Ri**2 - 2 * Ri**3) * np.exp(-0.05 * lam * t)
fig, ax = plt.subplots(figsize=(6.2, 3.6))
yr = t / 8766
ax.plot(yr, R, color=C["ink"], lw=1.6, label="simplex")
ax.plot(yr, Rt, color=C["blue"], lw=1.6, label="TMR, perfect voter")
ax.plot(yr, Rt * np.exp(-lv * t), color=C["sky"], lw=1.2, ls="--", label="TMR, 100 FIT voter")
ax.plot(yr, Rb, color=C["orange"], lw=1.2, ls="-.", label="TMR, 5 % common cause")
ax.axvline(3, color=C["grey"], lw=0.7, ls=":"); ax.text(3.5, 0.08, "3-year design life", fontsize=8, color=C["grey"])
xc = np.log(2) / lam / 8766
ax.plot(xc, 0.5, "o", color=C["red"]); ax.annotate(f"crossover at ln2/λ = {xc:.1f} yr", (xc, 0.5), xytext=(6, 8), textcoords="offset points", fontsize=8, color=C["red"])
ax.set_xlabel("Mission time (years)"); ax.set_ylabel("Reliability")
ax.set_xlim(0, 60); ax.set_ylim(0, 1.02); ax.legend(loc="upper right", fontsize=8)
save(fig, "fig_S6_08_3_tmr_reliability")
