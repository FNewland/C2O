#!/usr/bin/env python3
"""Figure 3.1: EOSAT-1 mission-success reliability block diagram (18 blocks of
analysis/ch03_rbd_eosat1.py), drawn as a series chain in three rows, with each block's
arrangement and its 3-year reliability."""
from d4_fig_common_ch01_04 import COLORS, save, analysis
import matplotlib.pyplot as plt

ch3 = analysis("ch03_rbd_eosat1")
R3, rows = ch3.system_r()
rmap = dict(rows)
arr = {n: a for n, _, a, _ in ch3.BLOCKS}
lab_arr = {"single": "", "series": "series", "cold": "cold pair", "k_of_n": ""}
fig, ax = plt.subplots(figsize=(11, 5.6))
ax.axis("off"); ax.set_xlim(-0.6, 12.4); ax.set_ylim(-0.4, 6.2)
per_row = 6
w, h = 1.62, 1.05
col = {"single": COLORS["band"], "series": COLORS["band"], "cold": "#d9ecee", "k_of_n": "#d9ecee"}
for i, (n, ty, a, p) in enumerate(ch3.BLOCKS):
    rrow, k = divmod(i, per_row)
    x = 0.4 + k * 2.0
    y = 5.0 - rrow * 2.1
    ec = COLORS["accent_2"] if (a in ("single", "series") and 1 - rmap[n] > 0.015) else COLORS["grey"]
    ax.add_patch(plt.Rectangle((x, y - h / 2), w, h, fc=col[a], ec=ec, lw=1.6 if ec == COLORS["accent_2"] else 0.8))
    name = n.replace(" (1 of 2)", "\n1 of 2").replace(" (3 of 4)", "\n3 of 4").replace(" P/R", "\nP/R cold").replace(
        " A/B", " A/B\ncold").replace(" (3)", "\n3 in series").replace("S-band patch release", "S-band patch\nrelease (one-shot)")
    ax.text(x + w / 2, y + 0.12, name, ha="center", va="center", fontsize=6.9, color=COLORS["ink"])
    ax.text(x + w / 2, y - 0.38, f"R = {rmap[n]:.4f}", ha="center", va="center", fontsize=6.6, color=COLORS["grey"])
    if k < per_row - 1 and i < len(ch3.BLOCKS) - 1:
        ax.plot([x + w, x + 2.0], [y, y], color=COLORS["ink"], lw=0.9)
    elif i < len(ch3.BLOCKS) - 1:
        ax.plot([x + w, x + w + 0.25, x + w + 0.25, 0.15, 0.15, 0.4], [y, y, y - 1.05, y - 1.05, y - 2.1, y - 2.1],
                color=COLORS["ink"], lw=0.9)
ax.plot([-0.2, 0.4], [5.0, 5.0], color=COLORS["ink"], lw=0.9)
ax.text(-0.25, 5.0, "in", ha="right", va="center", fontsize=8)
last_x = 0.4 + 5 * 2.0 + w
ax.plot([last_x, last_x + 0.3], [0.8, 0.8], color=COLORS["ink"], lw=0.9)
ax.text(last_x + 0.35, 0.8, "out", ha="left", va="center", fontsize=8)
ax.text(0.0, -0.25, f"Series product of the 18 blocks: R(3 y) = {R3:.3f}.  Shaded blue: redundant blocks.  "
        "Orange outline: single blocks with 1 - R > 0.015.", fontsize=8, color=COLORS["ink"])
save(fig, "fig_d4_03_1_rbd_eosat1")
