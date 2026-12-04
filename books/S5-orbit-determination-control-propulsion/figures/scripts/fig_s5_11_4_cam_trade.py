"""Figure 11.4: Pc of the synthetic CDM after a tangential burn, against dv and lead time (best sign of burn),
with the 1e-4 threshold and 3e-6 target contours (analysis/ch11_pc.py)."""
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
import ch11_pc as pc
lead = np.linspace(0.05, 6.0, 240); dvs = np.logspace(-3, -0.7, 160)
L, DV = np.meshgrid(lead, dvs)
def best(dv, k):
    return min(pc.pc_small(pc.after_burn(s * dv, k * pc.T), pc.P) for s in (1.0, -1.0))
Z = np.vectorize(best)(DV, L)
Z = np.clip(Z, 1e-14, 1)
fig, ax = plt.subplots(figsize=(6.8, 4.4))
cs = ax.contourf(L, DV * 1e3, np.log10(Z), levels=np.arange(-14, -2.5, 1), cmap="Blues_r")
cl = ax.contour(L, DV * 1e3, np.log10(Z), levels=[np.log10(3e-6), -4], colors=[COLORS["accent_2"], COLORS["ink"]], linewidths=[1.8, 1.0])
ax.clabel(cl, fmt={np.log10(3e-6): "3e-6", -4: "1e-4"}, fontsize=8)
ax.axhline(29.4, color=COLORS["accent_3"], ls="--", lw=1); ax.text(4.2, 33, "29.4 mm/s", fontsize=8, color=COLORS["accent_3"])
ax.set_yscale("log"); ax.set_xlabel("lead time from burn to TCA (orbits)"); ax.set_ylabel("tangential Δv (mm/s)")
cb = fig.colorbar(cs, ax=ax); cb.set_label("log10 Pc after burn")
ax.grid(False)
save(fig, "fig_s5_11_4_cam_trade", OUT, strict=False)
