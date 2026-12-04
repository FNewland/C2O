"""Figure 15.2: EOSAT-1 lifetime from 513 km against deployed sail area (effective area 0.5 x sail + 0.070 m2 body) for four density scenarios (analysis/ch15_sail_sizing.py)."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
sys.path.insert(0, str(VOL / "analysis"))
import numpy as np
import matplotlib.pyplot as plt
from c2o_core.plotting import apply_style, save, COLORS
apply_style()
OUT = VOL / "figures" / "out"
def J(name):
    return json.loads((VOL / "analysis" / f"{name}_out.json").read_text())
d = J("ch15_sail_sizing")["S3"]
a = np.array(d["areas"])
fig, ax = plt.subplots(figsize=(6.6, 4.0))
lab = {"exp_mean": "exponential, mean activity", "exp_min": "exponential, 0.35 x mean", "cycle_weak": "NRLMSIS 2.1, weak cycle 26", "F70": "NRLMSIS 2.1, F10.7 = 70 sustained"}
for k, l in lab.items():
    ax.semilogy(a, d[k], marker="o", ms=3, label=l)
ax.axhline(5, color=COLORS["accent_2"], ls="--", lw=1); ax.text(3.0, 5.5, "5-year rule", color=COLORS["accent_2"], fontsize=8)
ax.axvline(2.0, color=COLORS["grey"], lw=0.8, ls=":"); ax.text(2.05, 15, "X7 what-if 2 m$^2$", fontsize=8, color=COLORS["grey"])
ax.set_xlabel("deployed sail area (m$^2$)"); ax.set_ylabel("lifetime from 513 km (years)"); ax.legend(fontsize=8)
save(fig, "fig_s5_15_2_sail", OUT, strict=False)
