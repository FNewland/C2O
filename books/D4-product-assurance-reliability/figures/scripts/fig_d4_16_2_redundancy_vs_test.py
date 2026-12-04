#!/usr/bin/env python3
"""Figure 16.2: reliability bought by functional test hours (Chapter 7 equivalent-age model on
the GSFC Weibull) against reliability bought by redundancy (RBD ratios of Chapter 3), on the
composite three-year measure of Chapter 16 (assumption A16-1). Values from
analysis/ch16_redundancy_vs_test.py."""
import numpy as np
from _d4style import plt, COLORS, save
import ch16_redundancy_vs_test as a

h = np.linspace(0, 2000, 401)
fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.8))
ax = axs[0]
for k, col in ((1.0, COLORS["accent"]), (0.5, COLORS["accent_2"]), (0.25, COLORS["accent_3"])):
    ax.plot(h, [a.r_window(x, 1095.75, k) / a.R3y0 for x in h], color=col, label=f"test hours, k = {k}")
ax.axhline(a.mag_ratio_3y, color=COLORS["ink"], ls="--", lw=1)
ax.text(1990, a.mag_ratio_3y + 0.012, "second magnetometer", ha="right", fontsize=8)
ax.axhline(a.arch_ratio_3y, color=COLORS["grey"], ls=":", lw=1.2)
ax.text(1990, a.arch_ratio_3y + 0.012, "all EOSAT-1 redundancy vs single string", ha="right", fontsize=8, color=COLORS["grey"])
ax.set_xlabel("Powered system functional test, h"); ax.set_ylabel("Gain in 3-year survival (ratio)")
ax.set_ylim(0.98, 1.75); ax.legend(frameon=False, fontsize=8, loc="upper left")
ax.set_title("(a) Gain against test hours", fontsize=10)
ax = axs[1]
for lab, scale, col in (("baseline architecture", 1.0, COLORS["accent"]), ("with second magnetometer", a.mag_ratio_3y, COLORS["ink"]),
                        ("single string", 1 / a.arch_ratio_3y, COLORS["grey"])):
    ax.plot(h, [a.r_window(x, 1095.75, 0.5) * scale for x in h], color=col, label=lab)
ax.set_xlabel("Powered system functional test, h (k = 0.5)"); ax.set_ylabel("Composite 3-year success probability")
ax.set_ylim(0.05, 0.13); ax.legend(frameon=False, fontsize=8, loc="lower right")
ax.set_title("(b) Composite measure", fontsize=10)
save(fig, "fig_d4_16_2_redundancy_vs_test")
