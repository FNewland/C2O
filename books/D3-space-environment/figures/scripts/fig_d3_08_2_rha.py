"""Figure 8.2: radiation hardness assurance flow for EOSAT-1 (schematic)."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from _style_ch05_08 import setup, save
setup()
steps = ["Environment\nspecification\n(Ch. 3-4)", "Dose-depth and\nsector analysis\n(Ch. 6)",
         "Local TID, DDD,\nSEE rates per part\n(Ch. 6-8)", "Part data review:\nheritage, test\nreports, databases",
         "RDM check\nper part", "Mitigate: shield,\nderate, EDAC,\nreplace, test", "RHA report and\ndeclared margins"]
fig, ax = plt.subplots(figsize=(8.6, 3.0)); ax.axis("off")
w, h, gap = 1.05, 0.9, 0.18
for i, s in enumerate(steps):
    x = i * (w + gap)
    ax.add_patch(FancyBboxPatch((x, 0), w, h, boxstyle="round,pad=0.02", fc="#E8F1F8" if i != 4 else "#FBE9DF", ec="#0072B2" if i != 4 else "#D55E00"))
    ax.text(x + w / 2, h / 2, s, ha="center", va="center", fontsize=7.6)
    if i < len(steps) - 1:
        ax.annotate("", (x + w + gap, h / 2), (x + w, h / 2), arrowprops=dict(arrowstyle="->", color="0.3"))
x4 = 4 * (w + gap); x5 = 5 * (w + gap)
ax.annotate("", (x4 + w / 2, h + 0.02), (x5 + w / 2, h + 0.02), arrowprops=dict(arrowstyle="->", color="#D55E00", connectionstyle="arc3,rad=0.5"))
ax.text((x4 + x5) / 2 + w / 2, h + 0.42, "RDM < required: iterate", ha="center", fontsize=7.6, color="#D55E00")
ax.set_xlim(-0.1, 7 * (w + gap)); ax.set_ylim(-0.2, 1.6)
save(fig, "fig_d3_08_2_rha.png")
