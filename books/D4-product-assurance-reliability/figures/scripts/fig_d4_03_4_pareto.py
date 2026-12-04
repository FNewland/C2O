#!/usr/bin/env python3
"""Figure 3.4: unreliability contribution by block at 3 years (Pareto), with the cumulative
share of the sum of block unreliabilities."""
from d4_fig_common_ch01_04 import COLORS, save, analysis
import matplotlib.pyplot as plt
import numpy as np

ch3 = analysis("ch03_rbd_eosat1")
R3, rows = ch3.system_r()
arr = {n: a for n, _, a, _ in ch3.BLOCKS}
c = sorted(((n, 1 - r) for n, r in rows), key=lambda x: -x[1])
names = [n for n, _ in c]; u = np.array([v for _, v in c])
fig, ax = plt.subplots(figsize=(9, 4.6))
cols = [COLORS["accent_6"] if arr[n] in ("cold", "k_of_n") else COLORS["accent"] for n in names]
ax.bar(range(len(u)), u, color=cols)
ax.set_xticks(range(len(u))); ax.set_xticklabels(names, rotation=60, ha="right", fontsize=7.5)
ax.set_ylabel("block unreliability 1 - R at 3 y")
ax2 = ax.twinx()
ax2.plot(range(len(u)), np.cumsum(u) / u.sum() * 100, color=COLORS["accent_2"], marker="o", ms=3, lw=1.2)
ax2.set_ylabel("cumulative share (%)", color=COLORS["accent_2"]); ax2.set_ylim(0, 105)
ax2.spines["right"].set_visible(True); ax2.grid(False)
ax.grid(alpha=0.3, axis="y")
ax.text(9, 0.022, "dark blue: single-string blocks\nteal: redundant blocks", fontsize=8, color=COLORS["ink"])
save(fig, "fig_d4_03_4_pareto")
