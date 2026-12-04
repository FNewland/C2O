"""Fig 4.1 -- three receiver architectures for a VHF payload: superheterodyne,
zero-IF (as in AD9361-class transceivers) and direct RF sampling. Schematic."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

import p2style as S

S.apply()
fig, ax = plt.subplots(figsize=(8.6, 4.4))
ax.set_xlim(0, 14.0); ax.set_ylim(0, 7.4); ax.axis("off")


def box(x, y, t, c=S.COL["blue"], w=1.25, h=0.62):
    ax.add_patch(FancyBboxPatch((x, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc="white", ec=c, lw=1.2))
    ax.text(x + w / 2, y, t, ha="center", va="center", fontsize=7.4)
    return x + w


def arrow(x0, x1, y):
    ax.annotate("", xy=(x1, y), xytext=(x0, y), arrowprops=dict(arrowstyle="->", lw=0.9, color=S.COL["ink"]))


rows = [
    ("Superheterodyne", 6.3, ["Preselect\nfilter", "LNA", "Image\nfilter", "Mixer\n(LO 1)", "IF filter\n10.7 MHz", "IF amp\n+ AGC", "ADC\n(IF or I/Q)", "DSP"]),
    ("Zero-IF\n(AD9361 class)", 3.9, ["Preselect\nfilter", "LNA", "I/Q mixer\n(LO = f_RF)", "Low-pass\nfilters", "Baseband\nAGC", "ADC\nI and Q", "DC, I/Q\ncorrection", "DSP"]),
    ("Direct RF\nsampling", 1.5, ["Preselect\nfilter", "LNA", "Anti-alias\nfilter", "Fast ADC", "Digital\nDDC", "Decimate", "DSP"]),
]
for name, y, blocks in rows:
    ax.text(0.05, y, name, va="center", fontsize=8.3, weight="semibold", color=S.COL["ink"])
    x = 2.15
    ax.plot([x - 0.3, x - 0.05], [y, y], color=S.COL["ink"], lw=0.9)
    ax.plot([x - 0.3, x - 0.3], [y, y + 0.35], color=S.COL["ink"], lw=0.9)
    ax.plot([x - 0.42, x - 0.18], [y + 0.35, y + 0.35], color=S.COL["ink"], lw=0.9)
    for k, b in enumerate(blocks):
        c = S.COL["purple"] if "DSP" in b or "DDC" in b or "Decimate" in b or "correction" in b else \
            (S.COL["green"] if "ADC" in b else S.COL["blue"])
        x1 = box(x, y, b, c=c)
        if k < len(blocks) - 1:
            arrow(x1, x1 + 0.18, y)
        x = x1 + 0.18
ax.text(6.7, 7.15, "analogue RF/IF (blue), conversion (green), digital (purple)", ha="center", fontsize=7.6, color=S.COL["grey"])
S.save(fig, "fig_P2_4_1_architectures")
