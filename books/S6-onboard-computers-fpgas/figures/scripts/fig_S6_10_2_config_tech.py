"""Figure 10.2 - qualitative comparison of FPGA configuration technologies."""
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


rows = ["Configuration upset by SEU", "Needs configuration scrubbing", "Live at power-up",
        "Reprogrammable in orbit", "Density and speed", "Typical space use"]
cols = ["SRAM-based", "Flash-based", "Antifuse"]
cells = [["Yes", "Not in normal operation*", "No"],
         ["Yes", "No", "No"],
         ["No: loads from external memory", "Yes", "Yes"],
         ["Yes, unlimited", "Yes, limited cycles", "No (one-time)"],
         ["Highest", "Medium", "Lowest"],
         ["Payload processing, SoCs", "Interfaces, control", "Control, glue logic"]]
good = {"No": 1, "Yes": 1}
colour = [["#fdf0e6", "#eaf4ea", "#eaf4ea"], ["#fdf0e6", "#eaf4ea", "#eaf4ea"],
          ["#fdf0e6", "#eaf4ea", "#eaf4ea"], ["#eaf4ea", "#f7f7e6", "#fdf0e6"],
          ["#eaf4ea", "#f7f7e6", "#fdf0e6"], ["#ffffff"] * 3]
fig, ax = plt.subplots(figsize=(7.0, 2.9)); ax.axis("off"); ax.grid(False)
t = ax.table(cellText=cells, rowLabels=rows, colLabels=cols, cellColours=colour, loc="center", cellLoc="center")
t.auto_set_font_size(False); t.set_fontsize(7); t.scale(1, 1.55)
for (r, c), cell in t.get_celld().items():
    cell.set_edgecolor("#9e9e9e"); cell.set_linewidth(0.5)
    if r == 0: cell.set_text_props(weight="bold")
ax.text(0, -0.02, "* the flash switches that hold the configuration do not flip like SRAM cells; user flip-flops still need protection.", transform=ax.transAxes, fontsize=6)
fig.savefig(OUT / "fig_S6_10_2_config_tech.png", dpi=200, bbox_inches="tight", pad_inches=0.08)
