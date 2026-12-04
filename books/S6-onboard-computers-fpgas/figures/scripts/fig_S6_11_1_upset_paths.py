"""Figure 11.1 - how a particle strike reaches an FPGA design."""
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
fig, ax = plt.subplots(figsize=(7.0, 3.6)); ax.axis("off"); ax.grid(False)
def b(x, y, w, h, t, c):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03", fc=c, ec="#1f1f1f", lw=0.8))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=6.8)
b(0.1, 1.5, 1.3, 0.9, "Ion or proton\nstrike", "#ffffff")
src = [(2.0, 3.0, "Configuration bit\n(LUT, routing, IO)", "#fdf0e6"), (2.0, 2.0, "User flip-flop\nor BRAM bit", "#e8eef5"),
       (2.0, 1.0, "Combinational node\n(transient pulse)", "#eaf4ea"), (2.0, 0.0, "Control logic\n(config port, PLL, POR)", "#f1e6f5")]
eff = ["Persistent change to\nthe circuit until scrub\nor reconfiguration", "Wrong state until\noverwritten or voted\nout", "SET: wrong only if\nlatched at a clock\nedge", "SEFI: device-level\nmalfunction, often\nneeds reconfiguration"]
fix = ["Readback or blind scrub;\nTMR so one domain may\nbe wrong", "TMR with feedback\nvoting; EDAC on BRAM", "Filtering, TMR with\nskewed sampling", "Watchdog, power cycle,\nreconfigure from\nprotected memory"]
for (x, y, t, c), e, f in zip(src, eff, fix):
    b(x, y, 1.6, 0.75, t, c); b(4.0, y, 1.6, 0.75, e, "#ffffff"); b(6.0, y, 1.7, 0.75, f, "#ffffff")
    ax.annotate("", xy=(2.0, y + 0.37), xytext=(1.45, 1.95), arrowprops=dict(arrowstyle="->", lw=0.7))
    ax.annotate("", xy=(4.0, y + 0.37), xytext=(3.62, y + 0.37), arrowprops=dict(arrowstyle="->", lw=0.7))
    ax.annotate("", xy=(6.0, y + 0.37), xytext=(5.62, y + 0.37), arrowprops=dict(arrowstyle="->", lw=0.7))
for x, t in ((2.8, "Where it lands"), (4.8, "Effect"), (6.85, "Mitigation")):
    ax.text(x, 3.95, t, ha="center", fontsize=8, weight="bold")
ax.set_xlim(0, 7.9); ax.set_ylim(-0.1, 4.1)
fig.savefig(OUT / "fig_S6_11_1_upset_paths.png", dpi=200, bbox_inches="tight", pad_inches=0.08)
