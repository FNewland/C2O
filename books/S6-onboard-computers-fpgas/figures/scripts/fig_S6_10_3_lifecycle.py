"""Figure 10.3 - an FPGA development flow and the reviews that gate it."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
ANA = VOL / "analysis"
for f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
                     "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#dddddd", "grid.linewidth": 0.5,
                     "figure.facecolor": "white", "axes.facecolor": "white"})
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]


from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(7.2, 3.4)); ax.axis("off"); ax.grid(False)
steps = ["Requirements\nand FPGA\nspecification", "Architecture\nand partitioning", "Detailed design\n(HDL) and\nverification", "Synthesis, place\nand route,\ntiming closure", "Validation on\nhardware\n(EM board)", "Release, flight\nprogramming\nand handover"]
reviews = ["SRR", "PDR", "CDR", "", "QR / AR", ""]
x = 0.2
for i, (s, r) in enumerate(zip(steps, reviews)):
    ax.add_patch(FancyBboxPatch((x, 1.2), 1.0, 1.25, boxstyle="round,pad=0.03", fc="#e8eef5", ec="#1f1f1f", lw=0.8))
    ax.text(x + 0.5, 1.82, s, ha="center", va="center", fontsize=6.5)
    if i < len(steps) - 1:
        ax.annotate("", xy=(x + 1.17, 1.82), xytext=(x + 1.03, 1.82), arrowprops=dict(arrowstyle="->", lw=0.8))
    if r:
        ax.plot([x + 1.1, x + 1.1], [0.75, 1.15], color=C[1], lw=1.2)
        ax.text(x + 1.1, 0.6, r, ha="center", va="top", fontsize=7, color=C[1], weight="bold")
    x += 1.2
ax.annotate("", xy=(0.7, 2.6), xytext=(4.3, 2.6), arrowprops=dict(arrowstyle="->", lw=0.8, color=C[0], connectionstyle="arc3,rad=0.25"))
ax.text(2.5, 3.15, "findings loop back", ha="center", fontsize=7, color=C[0])
ax.text(3.7, 0.12, "Review names are the project reviews a small mission commonly holds; ECSS-E-ST-20-40C sets the required activities and documents.", ha="center", fontsize=6)
ax.set_xlim(0, 7.4); ax.set_ylim(0, 3.4)
fig.savefig(OUT / "fig_S6_10_3_lifecycle.png", dpi=200, bbox_inches="tight", pad_inches=0.08)
