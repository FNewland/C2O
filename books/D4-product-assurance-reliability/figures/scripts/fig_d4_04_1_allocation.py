#!/usr/bin/env python3
"""Figure 4.1: allocation of R(3 y) >= 0.80 to EOSAT-1's six subsystems by equal and by
ARINC-type apportionment, against the predicted subsystem reliabilities (ch04_prediction 4C).
(Replaces the planned failure-attribution figure, for which no verified open data set was
available in this pass; see CHANGES_ch04.md.)"""
from d4_fig_common_ch01_04 import COLORS, SERIES, save, analysis
import matplotlib.pyplot as plt
import numpy as np

ch4 = analysis("ch04_prediction")
c = ch4.report()["4C"]
subs = list(c["pred"].keys())
x = np.arange(len(subs)); w = 0.26
fig, ax = plt.subplots(figsize=(8.6, 4.4))
ax.bar(x - w, [c["pred"][s] for s in subs], w, color=SERIES[0], label="predicted (Ch. 3 RBD)")
ax.bar(x, [c["equal"]] * len(subs), w, color=COLORS["grey_light"], label=f"equal apportionment ({c['equal']:.4f})")
ax.bar(x + w, [c["arinc"][s] for s in subs], w, color=SERIES[1], label="ARINC-type apportionment")
ax.set_xticks(x); ax.set_xticklabels([s.replace(", harness and thermal", ",\nharness, thermal") for s in subs], fontsize=8)
ax.set_ylim(0.88, 1.0); ax.set_ylabel("subsystem reliability at 3 y")
ax.legend(fontsize=8, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3); ax.grid(alpha=0.3, axis="y")
save(fig, "fig_d4_04_1_allocation")
