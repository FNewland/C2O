#!/usr/bin/env python3
"""Figure 15.2: EOSAT-1 structural-coverage policy by software category (Ch. 15 Table 15.3,
categories of Ch. 2 WE2.1, analysis/ch02_criticality.json). Values are the volume's policy, not quoted from a standard."""
import numpy as np
from _s7fig import plt, COLORS, save
crit = ["statement", "decision", "MC/DC"]
cats = ["B: boot loader, TC path,\nFDIR and safe-mode chain (9)", "C: time, S11, HK, stores,\nS6, payload control (6)", "D: large-data\ntransfer S13 (1)"]
vals = np.array([[100, 100, 100], [100, 90, 0], [80, 0, 0]])  # % targets; 0 = not required
fig, ax = plt.subplots(figsize=(9, 3.9))
w = 0.25; x = np.arange(len(cats))
cols = [COLORS["accent"], COLORS["accent_2"], COLORS["accent_3"]]
for i, c in enumerate(crit):
    bars = ax.bar(x + (i - 1) * w, vals[:, i], w, color=cols[i], label=c)
    for b, v in zip(bars, vals[:, i]):
        ax.text(b.get_x() + w / 2, v + 2, f"{v} %" if v else "not\nrequired", ha="center", fontsize=7.5)
ax.set_xticks(x); ax.set_xticklabels(cats, fontsize=8.5); ax.set_ylim(0, 125); ax.set_ylabel("coverage target (%)")
ax.legend(frameon=False, ncol=3, loc="upper center"); ax.grid(axis="x", visible=False)
save(fig, "fig_s7_15_2_cov")
