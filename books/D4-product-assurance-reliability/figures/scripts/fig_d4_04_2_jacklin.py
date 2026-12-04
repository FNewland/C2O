#!/usr/bin/env python3
"""Figure 4.2: small-satellite failure fractions (failed or partly failed) by period, Jacklin
(2019), with 95 % Wilson and Clopper-Pearson intervals from analysis/ch04_prediction.py."""
from d4_fig_common_ch01_04 import COLORS, SERIES, save, analysis
import matplotlib.pyplot as plt

ch4 = analysis("ch04_prediction")
b = ch4.report()["4B"]
labs = ["2000-2008", "2009-2016"]
fig, ax = plt.subplots(figsize=(6.4, 4.2))
for i, k in enumerate(labs):
    v = b[k]
    ax.errorbar(i - 0.08, v["p"], yerr=[[v["p"] - v["wilson"][0]], [v["wilson"][1] - v["p"]]], fmt="o",
                color=SERIES[0], capsize=5, label="Wilson 95 %" if i == 0 else None)
    ax.errorbar(i + 0.08, v["p"], yerr=[[v["p"] - v["cp"][0]], [v["cp"][1] - v["p"]]], fmt="s",
                color=SERIES[1], capsize=5, label="Clopper-Pearson 95 %" if i == 0 else None)
    ax.text(i + 0.18, v["p"], f"{v['x']}/{v['n']}", va="center", fontsize=8.5)
ax.set_xticks([0, 1]); ax.set_xticklabels(labs); ax.set_xlim(-0.5, 1.6); ax.set_ylim(0, 0.6)
ax.set_ylabel("fraction failed or partly failed")
ax.text(0.5, 0.55, f"difference {b['test']['diff']:.3f}, z = {b['test']['z']:.2f}, p = {b['test']['p_two_sided']:.4f}",
        ha="center", fontsize=8.5, color=COLORS["ink"])
ax.legend(fontsize=8, frameon=False, loc="lower right"); ax.grid(alpha=0.3, axis="y")
save(fig, "fig_d4_04_2_jacklin")
