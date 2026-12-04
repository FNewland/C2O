#!/usr/bin/env python3
"""Fig 8.2 -- uncorrectable SEC-DED words per year in the 256 MiB SDRAM against scrub period, for the
simulator rate and D3's physics rates (quiet LIS, quiet 400 MV, worst week); exact Poisson model."""
import json, math
import numpy as np
from s6_ch05_08_style import apply, save, C, ANALYSIS
import matplotlib.pyplot as plt

apply()
W = 2**26; DAY = 86400; YEAR = 365.25 * DAY
r7 = json.loads((ANALYSIS / "ch07_radiation.out.json").read_text())
g = lambda k: r7[k]["value"] / DAY
rates = [("simulator (12.96/day)", 1.5e-4, C["ink"], "-"),
         ("physics, quiet, LIS", g("quiet_upsets_per_day_256MB_LIS incl. check bits x39/32"), C["blue"], "--"),
         ("physics, quiet, 400 MV", g("quiet_upsets_per_day_256MB_FF400 incl. check bits x39/32"), C["green"], "-"),
         ("physics, worst week SEP", g("sep_ww_upsets_per_day_256MB incl. check bits x39/32"), C["red"], "-")]
T = np.logspace(1, np.log10(3 * YEAR), 300)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for lab, lam, col, ls in rates:
    x = lam / W * T
    u = W * (-np.expm1(-x) - x * np.exp(-x)) / T * YEAR
    ax.loglog(T / 3600, u, color=col, ls=ls, lw=1.5, label=lab)
for t, lab in ((1200, "20 min (E2)"), (DAY, "24 h (D3 X-3)")):
    ax.axvline(t / 3600, color=C["grey"], lw=0.7, ls=":"); ax.text(t / 3600 * 1.1, 3e-9, lab, fontsize=7.5, color=C["grey"], rotation=90)
ax.axhline(1e-3, color=C["orange"], lw=0.9); ax.text(0.004, 1.4e-3, "target 10$^{-3}$ per year (assumed)", fontsize=7.5, color=C["orange"])
ax.set_xlabel("Scrub period (h)"); ax.set_ylabel("Uncorrectable words per year")
ax.set_xlim(10 / 3600, 3 * YEAR / 3600); ax.set_ylim(1e-9, 1e3)
ax.legend(loc="upper left", fontsize=7.5)
save(fig, "fig_S6_08_2_scrub_curve")
