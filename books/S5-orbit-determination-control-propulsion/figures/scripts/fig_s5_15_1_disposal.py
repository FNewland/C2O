"""Figure 15.1: disposal dv against target perigee from 513 km, with residual lifetime of the resulting orbit for five density scenarios (analysis/ch15_disposal_scan.py)."""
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
d = J("ch15_disposal_scan")
hp = np.array(d["hp_km"])
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.0, 3.6))
a1.plot(hp, d["dv"], color=COLORS["ink"]); a1.axhline(34.32, color=COLORS["grey"], ls=":", lw=0.8)
a1.plot(390, 34.32, "o", color=COLORS["accent_2"]); a1.text(395, 36, "EOSAT-1: 390 km, 34.3 m/s (35.6 m/s as arcs)", fontsize=8, color=COLORS["accent_2"])
a1.set_xlabel("target perigee (km)"); a1.set_ylabel("disposal Δv (m/s)")
lab = {"exp_mean": "exponential, mean", "exp_min": "exponential, 0.35 x mean", "msis_cycle_nominal": "NRLMSIS, cycle 25 + nominal 26",
       "msis_cycle_weak": "NRLMSIS, cycle 25 + weak 26", "msis_F70": "NRLMSIS, F10.7 = 70 sustained"}
for k, l in lab.items():
    a2.semilogy(hp, d[k], marker="o", ms=3, label=l)
a2.axhline(5, color=COLORS["accent_2"], ls="--", lw=1); a2.text(332, 5.5, "5 years", fontsize=8, color=COLORS["accent_2"])
a2.axvline(390, color=COLORS["grey"], ls=":", lw=0.8)
a2.set_xlabel("target perigee (km), apogee 513 km"); a2.set_ylabel("residual lifetime (years)"); a2.legend(fontsize=7)
fig.tight_layout()
save(fig, "fig_s5_15_1_disposal", OUT, strict=False)
