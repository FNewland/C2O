"""Figure 11.4 - outcomes of single-fault injection into the three counters (analysis/ch11_tmr_overhead.py)."""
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
d = json.loads((ANA / "results_ch11_tmr.json").read_text())
fi = d["fault_injection"]; n = d["fault_injection_n"]
tops = ["cnt_simplex", "cnt_ltmr", "cnt_gtmr"]; names = ["Simplex", "Local TMR", "Global TMR"]
fig, ax = plt.subplots(figsize=(6.4, 2.8))
left = np.zeros(3)
for i, (k, col) in enumerate([("masked", "#bdbdbd"), ("corrected", C[2]), ("failure", C[1])]):
    v = np.array([fi[t][k] for t in tops]) * 100
    ax.barh(names, v, left=left, color=col, label=k)
    for y, (l, vv) in enumerate(zip(left, v)):
        if vv > 4:
            ax.text(l + vv / 2, y, f"{vv:.1f} %", ha="center", va="center", fontsize=7, color="white" if k != "masked" else "black")
    left += v
ax.set_xlim(0, 100); ax.set_xlabel(f"Share of {n} injections per design (%)")
ax.invert_yaxis(); ax.legend(frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0)); ax.grid(axis="y", visible=False)
fig.tight_layout()
fig.savefig(OUT / "fig_S6_11_4_fault_injection.png", dpi=200)
