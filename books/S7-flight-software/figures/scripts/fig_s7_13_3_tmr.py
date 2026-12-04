#!/usr/bin/env python3
"""Figure 13.3: reliability of one bit, simplex, TMR without refresh and TMR with repair
(scrubbing), against normalised time lambda*t. Closed forms of analysis/ch13_tmr_reliability.py:
R = exp(-x); R_TMR = 3R^2 - 2R^3; with repair the chain is integrated for mu/lambda = 10."""
import numpy as np
from scipy.linalg import expm
from _s7fig import plt, COLORS, save
x = np.linspace(0, 3, 400)
r = np.exp(-x); rt = 3 * r**2 - 2 * r**3
lam, mu = 1.0, 10.0
A = np.array([[-3 * lam, mu], [3 * lam, -(2 * lam + mu)]])
rr = np.array([(expm(A * t) @ np.array([1.0, 0.0])).sum() for t in x])
fig, ax = plt.subplots(figsize=(8, 4.4))
ax.plot(x, r, color=COLORS["ink"], lw=1.6, label="simplex, $R=e^{-\\lambda t}$")
ax.plot(x, rt, color=COLORS["accent_2"], lw=1.8, label="TMR, no refresh, $3R^2-2R^3$")
ax.plot(x, rr, color=COLORS["accent"], lw=1.8, label="TMR with repair, $\\mu/\\lambda=10$")
ax.axvline(np.log(2), color=COLORS["grey"], lw=0.8, ls=":")
ax.text(np.log(2) + 0.04, 0.9, "crossover $\\lambda t=\\ln 2$", fontsize=8, color=COLORS["grey"])
ax.set_xlabel("normalised time $\\lambda t$"); ax.set_ylabel("probability the bit is correct")
ax.set_xlim(0, 3); ax.set_ylim(0, 1.02); ax.legend(frameon=False, loc="lower left")
save(fig, "fig_s7_13_3_tmr")
