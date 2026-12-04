"""Figure 11.2: 2-D Pc against miss distance and covariance size, isotropic covariance, HBR 1.0 m
(exact: noncentral chi-square CDF with 2 degrees of freedom, equal to the series of analysis/ch11_pc.py)."""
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
d = np.logspace(0, 4, 160); s = np.logspace(0, 4, 160)
D, S = np.meshgrid(d, s)
from scipy.stats import ncx2
Z = ncx2.cdf((pc.HBR / S) ** 2, 2, (D / S) ** 2)
assert abs(ncx2.cdf((1 / 150.0) ** 2, 2, (200 / 150.0) ** 2) / pc.pc_circ_series(200.0, 150.0) - 1) < 1e-6
Z = np.clip(Z, 1e-12, 1)
fig, ax = plt.subplots(figsize=(6.4, 4.6))
cs = ax.contourf(D, S, np.log10(Z), levels=np.arange(-12, 0.5, 1), cmap="Blues")
cl = ax.contour(D, S, np.log10(Z), levels=[-6, -5, -4], colors=[COLORS["accent_2"]], linewidths=[0.8, 0.8, 1.8], linestyles="solid")
ax.clabel(cl, fmt={-6: "1e-6", -5: "1e-5", -4: "1e-4"}, fontsize=8, manual=False)
ax.plot(d, d / np.sqrt(2), color=COLORS["ink"], ls="--", lw=1)
ax.text(1.3, 3000, "dashed: σ = d/√2, the covariance size\nthat maximises Pc for a given miss", fontsize=8)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(1, 1e4)
ax.set_xlabel("miss distance d (m)"); ax.set_ylabel("1σ per axis, combined (m)")
cb = fig.colorbar(cs, ax=ax); cb.set_label("log10 Pc")
ax.grid(False)
save(fig, "fig_s5_11_2_pc_map", OUT, strict=False)
