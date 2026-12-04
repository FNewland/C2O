"""Figure 11.2 - unavailability and TMR defeat probability vs scrub period (analysis/ch11_fpga_scrub.py)."""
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


d = json.loads((ANA / "results_ch11_scrub.json").read_text())["curves"]
T = d["T_s"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.3))
lab = {"D1_low": "D1 low rate", "D1_high": "D1 high rate", "simulator": "simulator rate"}
for i, k in enumerate(["D1_low", "D1_high", "simulator"]):
    a1.loglog(T, d[k]["U"], color=C[i], lw=1.4, label=lab[k])
    a2.loglog(T, d[k]["P_tmr_life_G1"], color=C[i], lw=1.4, label=lab[k] + ", G = 1")
    a2.loglog(T, d[k]["P_tmr_life_G100"], color=C[i], lw=1.0, ls="--")
a1.set_xlabel("Scrub period T (s)"); a1.set_ylabel("Unavailability of simplex design")
a2.set_xlabel("Scrub period T (s)"); a2.set_ylabel("P(TMR defeated in 3 years)")
a1.set_title("(a) No TMR", fontsize=9); a2.set_title("(b) Global TMR (dashed: G = 100)", fontsize=9)
a1.legend(frameon=False, fontsize=7); a2.set_ylim(1e-12, 1)
for a in (a1, a2):
    a.axvline(60, color="#9e9e9e", lw=0.8, ls=":")
fig.tight_layout()
fig.savefig(OUT / "fig_S6_11_2_scrub_fpga.png", dpi=200)
