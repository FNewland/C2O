"""Ch05: ratio of the latitude-resolved pair rate L(i1, i2) to the uniform-shell average
U(i1, i2) for two circular families (no inclination spread), from
orrery.risk.core.flux.latitude_ratio. Analytic; deterministic.
Run from book/: python figures/scripts/ch05_ratio_map.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down
from orrery.risk.core import flux as fx

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch05_ratio_map.pdf"
g = np.arange(0.6, 180.0, 1.0)
I1, I2 = np.meshgrid(g, g, indexing="ij")
Z = fx.latitude_ratio(I1, I2)
fig, ax = plt.subplots(figsize=(6.0, 4.8))
lev = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.25, 1.5, 2.0, 3.0]
pc = ax.contourf(I1, I2, np.clip(Z, 0.4, 4.0), levels=[0.4] + lev + [4.0], cmap="cividis")
cs = ax.contour(I1, I2, Z, levels=[0.8, 1.0, 1.5, 2.0], colors="k", linewidths=0.6)
ax.clabel(cs, fmt="%.1f", fontsize=8)
for (a, b, t) in [(53, 53, "A"), (97.6, 82.5, "B"), (87.9, 87.9, "C"), (0.1 + 1, 97.6, "D")]:
    ax.plot(a, b, marker="o", mfc="white", mec="k", ms=5)
    ax.annotate(t, (a, b), xytext=(4, 4), textcoords="offset points", fontsize=9, color="white",
                bbox=dict(boxstyle="round,pad=0.15", fc="k", ec="none"))
cb = fig.colorbar(pc, ax=ax)
cb.set_label("$L/U$ (latitude-resolved / shell average)")
ax.set_xlabel("Inclination $i_1$ (deg)")
ax.set_ylabel("Inclination $i_2$ (deg)")
ax.set_aspect("equal")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
for a, b in [(53, 53), (97.6, 82.5), (98.6, 82.9), (87.9, 87.9), (97.6, 97.6), (0.1, 97.6), (53, 97.6)]:
    print(a, b, round(float(fx.latitude_ratio(np.array(a), np.array(b))), 3),
          round(float(fx.latitude_pair_factor_spread(np.array(a), np.array(b)) / fx._crossing_factor(np.array(a), np.array(b), 4096)), 3))
print("wrote", OUT)
