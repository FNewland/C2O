"""Figure 9.1 - Allan deviation of synthetic oscillator noise (analysis/ch09_cuc.py)."""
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

d = json.loads((ANA / "results_ch09_cuc.json").read_text())["adev"]
fig, ax = plt.subplots(figsize=(7.2, 3.8))
for i, (name, v) in enumerate(d.items()):
    ax.loglog(v["tau"], v["adev"], "o-", ms=3, lw=1.4, color=C[i], label=name)
ax.set_xlabel(r"Averaging time $\tau$ (s)")
ax.set_ylabel(r"Allan deviation $\sigma_y(\tau)$")
ax.text(1.5, 1.25e-9, r"white FM: slope $-1/2$", color=C[0], fontsize=8)
ax.text(700, 1.6e-9, r"random walk and drift: rising", color=C[0], fontsize=8)
ax.legend(frameon=False, title="Illustrative class", loc="center left", bbox_to_anchor=(1.01, 0.5))
fig.tight_layout()
fig.savefig(OUT / "fig_S6_09_1_adev.png", dpi=200)
