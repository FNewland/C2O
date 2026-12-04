"""Figure 3.3: EOSAT-1 OBC CPU demand by mode against capacity and limits
(analysis/ch03_cpu_budget.json)."""
import json
from _s6style_ch01_04 import *
import matplotlib.pyplot as plt

style()
d = json.loads((ANALYSIS / "ch03_cpu_budget.json").read_text())
modes = ["BOOTLOADER", "SAFE", "NOMINAL", "EMERGENCY"]
vals = [d["modes"][m]["dmips"] for m in modes]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
cols = [GREY, GREEN, BLUE, ORANGE]
b = ax.bar(modes, vals, color=cols, width=0.55)
for r, v in zip(b, vals):
    ax.text(r.get_x() + r.get_width() / 2, v + 1.5, f"{v:.0f} DMIPS\n({v/d['cap']*100:.0f} %)", ha="center", fontsize=7.5)
for y, lab, c, ls in ((d["target"], "design target 50 % (assumption)", GREEN, "--"),
                      (d["yellow"], "yellow 85 %", GOLD, "-"), (d["red"], "red 98 %", ORANGE, "-"),
                      (100, "one core at 80 MHz = 100 DMIPS", INK, ":")):
    ax.axhline(y / 100 * d["cap"], color=c, ls=ls, lw=1)
    dy = -3.8 if y == d["red"] else 0.8
    ax.text(3.45, y / 100 * d["cap"] + dy, lab, ha="right", fontsize=7, color=c)
ax.set_ylim(0, 110); ax.set_ylabel("CPU demand, DMIPS")
save(fig, "fig_S6_03_3_cpu_budget")
