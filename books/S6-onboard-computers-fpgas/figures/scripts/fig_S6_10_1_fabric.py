"""Figure 10.1 - schematic of an FPGA fabric (drawn, not from a source)."""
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


from matplotlib.patches import Rectangle, FancyBboxPatch
fig, ax = plt.subplots(figsize=(6.8, 4.6)); ax.axis("off"); ax.grid(False)
cols = {"clb": "#e8eef5", "bram": "#fdf0e6", "dsp": "#eaf4ea", "io": "#f1e6f5"}
nx, ny = 8, 6
for i in range(nx):
    for j in range(ny):
        x, y = 1 + i * 1.0, 1 + j * 0.9
        kind = "bram" if i == 2 else ("dsp" if i == 5 else "clb")
        ax.add_patch(Rectangle((x, y), 0.62, 0.55, fc=cols[kind], ec="#1f1f1f", lw=0.6))
        ax.text(x + 0.31, y + 0.27, {"clb": "LB", "bram": "BRAM", "dsp": "DSP"}[kind], ha="center", va="center", fontsize=6)
for i in range(nx + 1):
    ax.plot([0.85 + i * 1.0] * 2, [0.85, 0.85 + ny * 0.9], color="#9e9e9e", lw=0.8)
for j in range(ny + 1):
    ax.plot([0.85, 0.85 + nx * 1.0], [0.85 + j * 0.9] * 2, color="#9e9e9e", lw=0.8)
for i in range(nx):
    for y in (0.3, 0.85 + ny * 0.9 + 0.1):
        ax.add_patch(Rectangle((1.05 + i * 1.0, y), 0.5, 0.35, fc=cols["io"], ec="#1f1f1f", lw=0.6))
        ax.text(1.3 + i * 1.0, y + 0.17, "IO", ha="center", va="center", fontsize=6)
ax.add_patch(Rectangle((9.3, 3.2), 1.6, 0.9, fc="#ffffff", ec="#1f1f1f", lw=0.8))
ax.text(10.1, 3.65, "clock\nmanagement", ha="center", va="center", fontsize=7)
# zoom on a logic block
ax.add_patch(Rectangle((9.0, 0.5), 2.3, 2.2, fc="#ffffff", ec=C[0], lw=1.2))
ax.add_patch(Rectangle((9.2, 1.4), 0.9, 0.9, fc=cols["clb"], ec="#1f1f1f", lw=0.7)); ax.text(9.65, 1.85, "LUT4\n16 bits", ha="center", va="center", fontsize=6)
ax.add_patch(Rectangle((10.3, 1.55), 0.8, 0.6, fc="#ffffff", ec="#1f1f1f", lw=0.7)); ax.text(10.7, 1.85, "FF", ha="center", va="center", fontsize=7)
ax.add_patch(Rectangle((9.2, 0.7), 1.9, 0.45, fc="#ffffff", ec="#1f1f1f", lw=0.7)); ax.text(10.15, 0.92, "carry chain", ha="center", va="center", fontsize=6)
ax.annotate("", xy=(10.3, 1.85), xytext=(10.1, 1.85), arrowprops=dict(arrowstyle="->", lw=0.7))
ax.plot([8.05, 9.0], [1.25, 1.6], color=C[0], lw=0.8, ls=":")
ax.text(10.15, 2.45, "one logic element", ha="center", fontsize=7, color=C[0])
ax.text(4.9, 6.75, "Programmable routing (grey) joins logic blocks, memories, DSP slices and IO.\nEvery LUT bit, routing switch and IO setting is a configuration bit.", ha="center", fontsize=7)
ax.set_xlim(0, 11.5); ax.set_ylim(0, 7.2)
fig.savefig(OUT / "fig_S6_10_1_fabric.png", dpi=200, bbox_inches="tight", pad_inches=0.08)
