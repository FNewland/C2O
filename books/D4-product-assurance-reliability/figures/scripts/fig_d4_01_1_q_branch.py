#!/usr/bin/env python3
"""Figure 1.1: the ECSS-Q branch with the standards this book cites (identifiers and issues
from SOURCES.md)."""
from d4_fig_common_ch01_04 import COLORS, save
import matplotlib.pyplot as plt

TREE = [
    ("Q-10\nPA management", ["Q-ST-10C Rev.1 PA management", "Q-ST-10-04C critical items",
                              "Q-ST-10-09C Rev.1 nonconformance"]),
    ("Q-20\nQuality assurance", ["Q-ST-20C Rev.2 quality assurance", "Q-ST-20-10C off-the-shelf items"]),
    ("Q-30\nDependability", ["Q-ST-30C Rev.1 dependability", "Q-ST-30-02C FMEA/FMECA",
                             "Q-ST-30-09C availability", "Q-ST-30-11C Rev.2 derating",
                             "Q-HB-30-08A reliability data (obsolete)"]),
    ("Q-40\nSafety", ["Q-ST-40C Rev.1 safety", "Q-ST-40-02C hazard analysis", "Q-ST-40-12C fault tree"]),
    ("Q-60\nEEE components", ["Q-ST-60C Rev.4 EEE components", "Q-ST-60-13C Rev.2 commercial EEE",
                              "Q-ST-60-15C Rev.1 radiation hardness"]),
    ("Q-70\nMaterials, parts,\nprocesses", ["Q-ST-70C Rev.2 M&P", "Q-ST-70-02C outgassing",
                                            "Q-ST-70-26C Rev.1 crimping", "Q-ST-70-61C assembly"]),
    ("Q-80\nSoftware PA", ["Q-ST-80C Rev.2 software PA"]),
]
fig, ax = plt.subplots(figsize=(10, 6.2))
ax.axis("off"); ax.set_xlim(0, 7); ax.set_ylim(-6.3, 1.4)
ax.text(3.5, 1.05, "ECSS-Q  Space product assurance", ha="center", va="center", fontsize=11, color="white",
        fontweight="semibold", bbox=dict(boxstyle="round,pad=0.5", fc=COLORS["accent"], ec=COLORS["accent"]))
for i, (head, kids) in enumerate(TREE):
    x = 0.5 + i
    ax.plot([3.5, x], [0.75, 0.05], color=COLORS["grey"], lw=0.8)
    col = COLORS["accent_2"] if head.startswith("Q-30") or head.startswith("Q-10") else COLORS["accent_6"]
    ax.text(x, -0.25, head, ha="center", va="center", fontsize=8, color="white", fontweight="semibold",
            bbox=dict(boxstyle="round,pad=0.35", fc=col, ec=col))
    for j, k in enumerate(kids):
        y = -1.25 - 1.0 * j
        ax.plot([x, x], [-0.7, y + 0.25], color=COLORS["grey_light"], lw=0.8, zorder=0)
        ident, _, title = k.partition(" ")
        if ident.startswith("Q-ST") and "Rev" in title.split()[0]:
            ident = ident + " " + title.split()[0]; title = " ".join(title.split()[1:])
        ax.text(x, y, f"{ident}\n{title}", ha="center", va="center", fontsize=6.4, color=COLORS["ink"],
                bbox=dict(boxstyle="round,pad=0.3", fc=COLORS["band"], ec=COLORS["grey_light"]))
ax.text(0.0, -6.15, "Orange: the two branches this chapter and Chapters 2-7 rest on. Prefix ECSS- omitted.",
        fontsize=7, color=COLORS["grey"])
save(fig, "fig_d4_01_1_q_branch")
