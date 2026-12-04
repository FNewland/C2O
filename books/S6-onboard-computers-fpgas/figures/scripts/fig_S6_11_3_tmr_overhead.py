"""Figure 11.3 - resources of the 16-bit counter, simplex vs TMR (Yosys synth_ice40, analysis/ch11_tmr_overhead.py)."""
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


import numpy as np
d = json.loads((ANA / "results_ch11_tmr.json").read_text())["cells"]
tops = ["cnt_simplex", "cnt_ltmr", "cnt_gtmr"]; names = ["Simplex", "Local TMR", "Global TMR"]
kinds = [("SB_DFF", "Flip-flops"), ("SB_LUT4", "LUT4"), ("SB_CARRY", "Carry cells")]
fig, ax = plt.subplots(figsize=(6.2, 3.3))
x = np.arange(3); w = 0.26
for i, (k, l) in enumerate(kinds):
    v = [d[t].get(k, 0) for t in tops]
    bars = ax.bar(x + (i - 1) * w, v, w, color=C[i], label=l)
    for bx, vv in zip(x + (i - 1) * w, v):
        ax.text(bx, vv + 2, str(vv), ha="center", fontsize=7)
ax.set_xticks(x); ax.set_xticklabels(names); ax.set_ylabel("Cells")
ax.legend(frameon=False); ax.grid(axis="x", visible=False)
fig.tight_layout()
fig.savefig(OUT / "fig_S6_11_3_tmr_overhead.png", dpi=200)
