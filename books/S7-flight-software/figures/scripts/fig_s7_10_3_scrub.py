#!/usr/bin/env python3
"""Figure 10.3: expected number of uncorrectable (double-upset) EDAC words over the 3-year
design life against scrub period, for the analysis rate (E-6, 1/day) and the simulator's
training rate (12.96/day). Closed form N p(>=2) per interval, as analysis/ch10_edac_scrub.py."""
import numpy as np
from _s7fig import plt, COLORS, save
N = 256 * 2**20 * 8 // 64
LIFE = 3 * 365.25 * 86400
T = np.logspace(1, np.log10(LIFE), 300)
fig, ax = plt.subplots(figsize=(8.5, 4.4))
for lam_day, c, lab in ((1.0, COLORS["accent"], "1 upset/day (E-6, analysis)"),
                        (12.96, COLORS["accent_2"], "12.96 upsets/day (simulator training rate)")):
    mu = lam_day / 86400 / N * T
    p = -np.expm1(-mu) - mu * np.exp(-mu)
    ax.loglog(T / 3600, N * p * LIFE / T, color=c, label=lab)
ax.axvline(20 / 60, color=COLORS["grey"], ls="--", lw=1)
ax.text(20 / 60 * 1.15, 1e-9, "20 min scrub", fontsize=8, color=COLORS["grey"], rotation=90)
ax.axhline(1e-3, color=COLORS["grey"], ls=":", lw=1)
ax.text(1e-2, 1.6e-3, "target 1e-3 per mission", fontsize=8, color=COLORS["grey"])
ax.set_xlabel("scrub period (h); right edge = no scrubbing over 3 years")
ax.set_ylabel("expected uncorrectable words in 3 years")
ax.legend(loc="upper left")
save(fig, "fig_s7_10_3_scrub")
