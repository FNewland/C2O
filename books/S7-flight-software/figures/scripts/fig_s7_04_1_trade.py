#!/usr/bin/env python3
"""Figure 4.1: platform trade study for the EOSAT-1 OBC: weighted scores and the share of 20 000 random
weight vectors each option wins. Data: analysis/ch04_platform_trade.json."""
import json
from _s7fig import plt, COLORS, save, ANALYSIS
d = json.load(open(ANALYSIS / "ch04_platform_trade.json"))
o = d["options"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.8))
v = [d["weighted"][k] for k in o]
a1.bar(o, v, color=[COLORS["accent_2"] if k == d["winner"] else COLORS["accent"] for k in o])
for i, x in enumerate(v): a1.text(i, x + 0.05, f"{x:.2f}", ha="center", fontsize=8.5)
a1.set_ylim(0, 5); a1.set_ylabel("Weighted score (1-5)"); a1.set_title("Baseline weights", fontsize=10); a1.grid(axis="x", visible=False)
f = [100 * d["dirichlet_win_fraction"][k] for k in o]
a2.bar(o, f, color=[COLORS["accent_2"] if k == d["winner"] else COLORS["accent"] for k in o])
for i, x in enumerate(f): a2.text(i, x + 1.5, f"{x:.1f} %", ha="center", fontsize=8.5)
a2.set_ylim(0, 100); a2.set_ylabel("Share of random weight sets won (%)"); a2.set_title("Weight sensitivity (flat Dirichlet, N = 20 000)", fontsize=10); a2.grid(axis="x", visible=False)
fig.tight_layout()
save(fig, "fig_s7_04_1_trade")
