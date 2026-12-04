"""Figure 2.2: reliability versus time for single-string, hot pair, cold pair and 2-of-3,
from analysis/ch02_redundancy.json (lambda = 2000 FIT, k = 0.1, c = 0.99: assumptions)."""
import json
from _s6style_ch01_04 import *
import matplotlib.pyplot as plt

style()
d = json.loads((ANALYSIS / "ch02_redundancy.json").read_text())["curves"]
fig, ax = plt.subplots(figsize=(6.6, 3.8))
ax.plot(d["years"], d["single"], color=GREY, lw=1.6, label="single string")
ax.plot(d["years"], d["hot"], color=ORANGE, lw=1.6, label="hot pair, c = 0.99")
ax.plot(d["years"], d["cold"], color=BLUE, lw=2.0, label="cold pair, k = 0.1, c = 0.99")
ax.plot(d["years"], d["two_of_three"], color=GREEN, lw=1.6, ls="--", label="2-out-of-3 voting")
for t, lab in ((2, "2-yr active phase"), (3, "3-yr design life")):
    ax.axvline(t, color=GREY, lw=0.8, ls=":")
    ax.text(t + 0.12, 0.755, lab, rotation=90, fontsize=7, color=GREY, va="bottom")
ax.set_xlim(0, 15); ax.set_ylim(0.75, 1.005)
ax.set_xlabel("Mission time (years)"); ax.set_ylabel("Reliability R(t)")
ax.legend(loc="lower left", bbox_to_anchor=(0.3, 0.05), fontsize=8)
save(fig, "fig_S6_02_2_redundancy_reliability")
