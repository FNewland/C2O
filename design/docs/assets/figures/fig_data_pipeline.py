"""End-to-end data pipeline, instrument → user, as a vertical flow (Ch 4 §4.8.5).

Seven stages grouped by segment (space / ground / user), with the key sizing
parameter of each stage from the §4.8.5 table written beside it, and the
daily-balance condition (downlink capacity ≥ data generated) noted.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from oer_style import apply_style, COLORS, save

apply_style()

stages = [
    ("Instrument", "GB/day =\nrate × duty\ncycle", COLORS["accent"]),
    ("On-board\nstorage", "GB ≥ 1 day\nof data\n(2× margin)", COLORS["accent"]),
    ("Downlink", "GB/pass =\nrate × contact\ntime", COLORS["accent"]),
    ("Ground\nreception", "passes/day,\nstation\nnetwork", COLORS["accent_3"]),
    ("Processing\nL0→L1→L2", "latency (h):\nalgorithms,\ncompute", COLORS["accent_3"]),
    ("Archive", "catalogue,\nAPI, long-term\nstorage", COLORS["accent_3"]),
    ("User\ndelivery", "latency (h):\nnetwork\nbandwidth", COLORS["accent_2"]),
]
groups = [("Space segment", 0, 2), ("Ground segment", 3, 5), ("User segment", 6, 6)]

# Vertical flow (data units = inches) sized for the 4.42 in print column: stage
# boxes on the left, sizing parameter beside each, segment brackets on the right.
FS = 8.5
W = 5.3
BH, GIN, GOUT, FOOT = 0.42, 0.24, 0.4, 0.5
n = len(stages)
seg_of = [next(g for g, (_, a, b) in enumerate(groups) if a <= i <= b) for i in range(n)]
ys = []                                 # box bottoms, top to bottom
y = FOOT
for i in range(n - 1, -1, -1):
    ys.insert(0, y)
    if i > 0:
        y += BH + (GOUT if seg_of[i] != seg_of[i - 1] else GIN)
H = y + BH + 0.04
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")

XB, BW, XP = 0.05, 1.5, 1.75
cxb = XB + BW / 2
for i, (name, param, col) in enumerate(stages):
    y0 = ys[i]
    ax.add_patch(FancyBboxPatch((XB, y0), BW, BH, boxstyle="round,pad=0.02",
                                facecolor=col, edgecolor=col, linewidth=1))
    ax.text(cxb, y0 + BH / 2, name, ha="center", va="center", fontsize=FS,
            fontweight="bold", color="white", linespacing=1.05)
    ax.text(XP, y0 + BH / 2, param, ha="left", va="center", fontsize=FS,
            color=COLORS["ink"], linespacing=1.1)
    if i < n - 1:
        ax.add_patch(FancyArrowPatch((cxb, y0 - 0.03), (cxb, ys[i + 1] + BH + 0.03),
                                     arrowstyle="-|>", mutation_scale=10,
                                     color=COLORS["grey"], linewidth=1.3))

# segment brackets on the right
XS = 3.62
for name, a, b in groups:
    ya, yb = ys[b] - 0.02, ys[a] + BH + 0.02
    ax.plot([XS - 0.08, XS, XS, XS - 0.08], [ya, ya, yb, yb], color=COLORS["grey"], lw=1)
    ax.text(XS + 0.1, (ya + yb) / 2, name, ha="left", va="center", fontsize=9,
            fontweight="bold", color=COLORS["grey"])

# link type labels on the arrows that cross a segment boundary
for i, lab in ((2, "RF link\n(S/X-band)"), (5, "terrestrial\nnetwork")):
    ax.text(cxb + 0.1, (ys[i] + ys[i + 1] + BH) / 2, lab, ha="left", va="center",
            fontsize=FS, color=COLORS["grey"], style="italic", linespacing=1.05)

ax.text(XB, 0.04,
        "Sustainability condition: daily downlink capacity ≥ daily data generated,\n"
        "otherwise on-board storage fills.",
        ha="left", va="bottom", fontsize=FS, style="italic", color=COLORS["accent_2"],
        linespacing=1.15)

save(fig, Path(__file__).stem, pad=0.05)
