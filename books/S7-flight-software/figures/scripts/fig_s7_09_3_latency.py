#!/usr/bin/env python3
"""Figure 9.3: false-alarm rate and worst detection latency against the S12 repetition
count R, 1 Hz sampling. Closed form (1-p) p^R per sample, as analysis/ch09_fdir_latency.py."""
import numpy as np
from _s7fig import plt, COLORS, save
R = np.arange(1, 9)
fig, ax = plt.subplots(figsize=(8, 4.4))
for p, c in ((0.02, COLORS["accent"]), (0.00135, COLORS["accent_2"])):
    ax.semilogy(R, 86400 * (1 - p) * p ** R, "o-", color=c, label=f"per-sample exceedance p = {p}")
ax.axhline(1 / 365.25, color=COLORS["grey"], ls="--", lw=1)
ax.text(6.3, 1 / 365.25 * 1.6, "one per year", fontsize=8, color=COLORS["grey"])
ax.set_xlabel("repetition count R (consecutive violating samples)")
ax.set_ylabel("false triggers per day")
ax.set_ylim(1e-12, 1e4)
ax2 = ax.twinx(); ax2.plot(R, R * 1.0, "s:", color=COLORS["accent_3"], label="worst detection latency")
ax2.set_ylabel("worst detection latency (s)", color=COLORS["accent_3"]); ax2.grid(False)
ax2.spines["right"].set_visible(True)
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper right")
save(fig, "fig_s7_09_3_latency")
