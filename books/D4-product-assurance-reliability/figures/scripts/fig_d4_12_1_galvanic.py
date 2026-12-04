#!/usr/bin/env python3
"""Fig 12.1 -- Galvanic compatibility codes for the metal couples a 6U CubeSat is likely to contain,
a subset of ECSS-Q-ST-70C Rev.2 Table 5-1 (0 no restriction ... 3 specific measures needed)."""
import json
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import style_ch09_12 as S
S.apply()
G = json.loads((S.ROOT / "books/D4-product-assurance-reliability/analysis/data/ch12_galvanic_subset.json").read_text())
names = ["Al-Cu alloy", "Al pure / Al-Zn", "SS 300", "Ti alloy", "Ni", "Au", "Sn-Pb", "Cu/brass"]
n = len(names); M = np.full((n, n), np.nan)
for k, v in G.items():
    a, b = [s.strip() for s in k.split("|")]
    i, j = names.index(a), names.index(b); M[i, j] = M[j, i] = v
fig, ax = plt.subplots(figsize=(5.8, 4.8))
cmap = ListedColormap(["#e8f1e8", "#cfe3f3", "#f6d9b8", "#e39a7a"])
ax.imshow(np.ma.masked_invalid(M), cmap=cmap, vmin=-0.5, vmax=3.5)
for i in range(n):
    for j in range(n):
        if not np.isnan(M[i, j]): ax.text(j, i, f"{int(M[i, j])}", ha="center", va="center", fontsize=9)
        elif i == j: ax.text(j, i, "–", ha="center", va="center", color=S.GREY)
ax.set_xticks(range(n)); ax.set_xticklabels(names, rotation=40, ha="right", fontsize=8)
ax.set_yticks(range(n)); ax.set_yticklabels(names, fontsize=8)
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
fig.text(0.02, -0.02, "0 no restriction · 1 non-controlled environment · 2 clean room only · 3 specific measures needed", fontsize=7.5)
S.save(fig, "fig_d4_12_1_galvanic")
