#!/usr/bin/env python3
"""Figure 2.3: R(t) of the EOSAT-1 OBC over 0-5 years: single unit and cold pair (dormant
ratio 0.1), C2O planning rate 1500 FIT; first-order approximation 1 - lambda t for comparison."""
from d4_fig_common_ch01_04 import COLORS, save, analysis
import matplotlib.pyplot as plt
import numpy as np

ch3 = analysis("ch03_rbd_eosat1")
yrs = np.linspace(0, 5, 400); t = yrs * ch3.HPY
f = ch3.FIT["obc"]
single = np.exp(-ch3.lam(f) * t)
pair = np.array([ch3.r_cold(f, x) for x in t])
fig, ax = plt.subplots(figsize=(7.6, 4.3))
ax.plot(yrs, single, color=COLORS["accent"], lw=1.8, label="single OBC, 1500 FIT")
ax.plot(yrs, 1 - ch3.lam(f) * t, color=COLORS["accent"], lw=1.0, ls=":", label=r"first-order $1-\lambda t$")
ax.plot(yrs, pair, color=COLORS["accent_2"], lw=1.8, label="cold pair OBC-A/B, d = 0.1")
ax.axvline(3.0, color=COLORS["grey"], lw=0.8, ls="--")
ax.text(3.05, 0.935, "design life 3 y", fontsize=8, color=COLORS["grey"])
for y, r, c in ((3.0, ch3.r_exp(f), COLORS["accent"]), (3.0, ch3.r_cold(f), COLORS["accent_2"])):
    ax.plot(y, r, "o", color=c, ms=4)
ax.annotate(f"{ch3.r_exp(f):.4f}", (3.0, ch3.r_exp(f)), (3.3, 0.955), fontsize=8, color=COLORS["accent"],
            arrowprops=dict(arrowstyle="-", color=COLORS["accent"], lw=0.6))
ax.annotate(f"{ch3.r_cold(f):.5f}", (3.0, ch3.r_cold(f)), (3.3, 0.99), fontsize=8, color=COLORS["accent_2"],
            arrowprops=dict(arrowstyle="-", color=COLORS["accent_2"], lw=0.6))
ax.set_ylim(0.92, 1.002); ax.set_xlim(0, 5)
ax.set_xlabel("mission time (years)"); ax.set_ylabel("reliability R(t)")
ax.legend(fontsize=8, frameon=False, loc="lower left"); ax.grid(alpha=0.3)
save(fig, "fig_d4_02_3_obc_rt")
