#!/usr/bin/env python3
"""Figure 2.2: ECSS-Q-ST-80C Rev.2 software criticality categories beside NASA NPR 7150.2D software
classes, with EOSAT-1's components (analysis/ch02_criticality.json). The correspondence is
approximate: ECSS categorises by consequence of failure, NASA classes by the software's role."""
import json
from _s7fig import plt, box, COLORS, save, ANALYSIS
d = json.load(open(ANALYSIS / "ch02_criticality.json"))
fig, ax = plt.subplots(figsize=(10, 5.4)); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
ecss = [("A", "catastrophic"), ("B", "critical"), ("C", "major"), ("D", "minor or\nnegligible")]
nasa = [("A", "human-rated space software"), ("B", "non-human space-rated,\nprimary mission objectives"),
        ("C", "mission support; CubeSat\nand SmallSat mission software"), ("D", "basic science and\nengineering design tools"),
        ("E", "design concept, research"), ("F", "business and IT")]
ax.text(4.0, 5.7, "ECSS-Q-ST-80C Rev.2\ncategory (consequence)", ha="center", fontsize=8.5, weight="semibold", color=COLORS["accent"])
ax.text(8.2, 5.7, "NPR 7150.2D class (role)", ha="center", fontsize=8.5, weight="semibold", color=COLORS["accent_2"])
ax.text(1.4, 5.7, "EOSAT-1 OBSW\ncomponents (E-4)", ha="center", fontsize=8.5, weight="semibold", color=COLORS["grey"])
yE = {}
for i, (c, t) in enumerate(ecss):
    y = 4.6 - i * 1.15; yE[c] = y
    box(ax, 3.1, y, 1.8, 0.8, f"{c}: {t}", fs=8)
yN = {}
for i, (c, t) in enumerate(nasa):
    y = 4.9 - i * 0.85; yN[c] = y
    box(ax, 6.7, y, 3.1, 0.66, f"Class {c}: {t}", fc=COLORS["band_2"], ec=COLORS["accent_2"], fs=7.2)
for a, b in [("A", "A"), ("B", "B"), ("B", "C"), ("C", "C"), ("C", "D"), ("D", "D"), ("D", "E")]:
    ax.plot([4.9, 6.7], [yE[a] + 0.4, yN[b] + 0.33], color=COLORS["grey_light"], lw=1)
n = {c: sum(1 for x in d["components"] if x["category"] == c) for c in "ABCD"}
txt = {"A": "none (%d)" % n["A"],
       "B": "%d: boot loader, TC path, watchdog,\nS12, S19, OBCP 2, mode manager,\nEPS load shed, AOCS" % n["B"],
       "C": "%d: time, S11 schedule, HK,\nS15 stores, S6 memory, payload" % n["C"],
       "D": "%d: S13 large data" % n["D"]}
for c, t in txt.items():
    ax.text(2.95, yE[c] + 0.4, t, fontsize=7.3, va="center", ha="right", color=COLORS["ink"])
save(fig, "fig_s7_02_2_class_map")
