#!/usr/bin/env python3
"""Figure 2.2: bathtub hazard (infant mortality + constant + wear-out) with the
GSFC CubeSat Weibull hazard (Kaminskiy 2015: beta 0.54, eta 200.25 d) on the infant-mortality
branch. The constant term is the
EOSAT-1 single-string prediction of Chapter 3 (as an equivalent constant rate); the wear-out
term is illustrative, not data."""
from d4_fig_common_ch01_04 import COLORS, save, analysis
import matplotlib.pyplot as plt
import numpy as np

ch2 = analysis("ch02_distributions")
t = np.linspace(1, 3000, 3000)                    # days
h_gsfc = ch2.weib_h(t)                            # per day
ch3 = analysis("ch03_rbd_eosat1")
lam_c = -np.log(ch3.system_r(redundant=False)[0]) / ch3.T * 24.0   # EOSAT-1 single-string prediction, per day
h_wear = (3.0 / 3000) * (t / 3000) ** 2.0         # illustrative Weibull wear-out, beta 3, eta 3000 d
fig, ax = plt.subplots(figsize=(8, 4.4))
ax.plot(t, h_gsfc + lam_c + h_wear, color=COLORS["ink"], lw=1.8, label="schematic bathtub (sum)")
ax.plot(t, h_gsfc, color=COLORS["accent_2"], lw=1.6, ls="--",
        label=r"GSFC CubeSat Weibull, $\beta$ = 0.54, $\eta$ = 200.25 d")
ax.plot(t, np.full_like(t, lam_c), color=COLORS["accent"], lw=1.2, ls=":", label="constant term: EOSAT-1 single-string prediction")
ax.plot(t, h_wear, color=COLORS["accent_3"], lw=1.2, ls="-.", label=r"wear-out term, illustrative ($\beta$ = 3, $\eta$ = 3000 d)")
ax.set_yscale("log"); ax.set_ylim(1e-4, 5e-2); ax.set_xlim(0, 3000)
ax.set_xlabel("time since launch (days)"); ax.set_ylabel("hazard rate (per day)")
for x, lab in ((30, "30 d"), (365, "1 y"), (1096, "3 y")):
    ax.axvline(x, color=COLORS["grey_light"], lw=0.8)
    ax.text(x + 20, 3.4e-2, lab, fontsize=8, color=COLORS["grey"])
ax.legend(fontsize=8, frameon=False, loc="upper right", bbox_to_anchor=(1.0, 0.88))
ax.grid(alpha=0.3, which="both")
save(fig, "fig_d4_02_2_bathtub")
