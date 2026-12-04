"""Figure 1.1: environment -> effect -> requirement -> verification chain for EOSAT-1
(schematic; matplotlib boxes). Run: python3 figures/scripts/fig_d3_01_3_chain.py"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from style_d3_ch01_04 import apply_style, save, C

apply_style()
rows = [
    ("Sun: EUV\n(F10.7)", "Thermosphere\ndensity, atomic\noxygen", "Drag, decay,\nAO erosion",
     "ΔV budget,\ndisposal plan,\nmaterials list", "Ch. 10,\n14"),
    ("Solar wind,\nCMEs (Kp, Ap)", "Storms, auroral\nprecipitation", "Charging,\ndrag spikes,\nfield errors",
     "Grounding rules,\nstorm operations", "Ch. 9,\n13, 16"),
    ("Geomagnetic\nfield", "Trapped belts,\nSAA", "TID, SEE\nin the SAA",
     "Shielding,\npart rating,\nEDAC", "Ch. 2, 3,\n6, 7"),
    ("Flares, SEP\nevents, GCR", "Energetic\nprotons and\nheavy ions", "SEU, SEL,\nDDD",
     "SEL protection,\nscrub period,\narray EOL factor", "Ch. 4,\n7, 8"),
]
heads = ["Source\n(index)", "Environment", "Effect on\nEOSAT-1", "Requirement or\ndesign response",
         "Chapters"]
xs = [0.0, 2.15, 4.3, 6.45, 8.85]; ws = [1.95, 1.95, 1.95, 2.2, 1.1]
fig, ax = plt.subplots(figsize=(7.6, 3.9))
ax.set_xlim(-0.1, 10.05); ax.set_ylim(-0.2, 5.0); ax.axis("off")
cols = [C["band2"], C["band"], "#eef6ee", "#f3ecf7", "#f2f2f2"]
for j, h in enumerate(heads):
    ax.text(xs[j] + ws[j] / 2, 4.75, h, ha="center", va="center", fontsize=7.8, weight="bold")
for i, r in enumerate(rows):
    y = 3.6 - i * 1.15
    for j, txt in enumerate(r):
        ax.add_patch(FancyBboxPatch((xs[j], y), ws[j], 0.9, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=cols[j], ec=C["grey"], lw=0.6))
        ax.text(xs[j] + ws[j] / 2, y + 0.45, txt, ha="center", va="center", fontsize=7.0)
        if j < 4:
            ax.annotate("", xy=(xs[j + 1] - 0.03, y + 0.45), xytext=(xs[j] + ws[j] + 0.03, y + 0.45),
                        arrowprops=dict(arrowstyle="->", color=C["ink"], lw=0.7))
save(fig, "fig_d3_01_1_chain")
