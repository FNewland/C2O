"""Ch06: covariance dilution. 2-D Pc (orrery.analytics.conjunction.pc_circle_2d) for an
isotropic encounter-plane covariance of 1-sigma s against s / miss, for a 1 km miss and
hard-body radii of 5, 10 and 20 m; the Pc-maximising s = miss / sqrt 2 and Orrery's
dilution flag (s > 2 miss / sqrt 2). Analytic; deterministic.
Run from book/: python figures/scripts/ch06_dilution.py"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down
from orrery.analytics import conjunction as cj

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch06_dilution.pdf"
miss = 1.0
ratio = np.logspace(-1.3, 1.5, 300)
fig, ax = plt.subplots(figsize=(6.5, 3.4))
for R, c, ls in [(0.005, "#009E73", "-."), (0.010, "#0072B2", "-"), (0.020, "#D55E00", "--")]:
    pc = [cj.pc_circle_2d([miss, 0.0], np.eye(2) * (r * miss) ** 2, R) for r in ratio]
    ax.loglog(ratio, np.maximum(pc, 1e-12), color=c, ls=ls, lw=1.6, label=f"$R_{{HB}}$ = {R*1000:.0f} m")
    ax.plot([1 / math.sqrt(2)], [cj.pc_max_alfano(miss, R)], marker="o", color=c, mfc="white")
ax.axvline(1 / math.sqrt(2), color="0.4", lw=0.8)
ax.axvline(2 / math.sqrt(2), color="0.4", lw=0.8, ls=":")
ax.axvspan(2 / math.sqrt(2), ratio[-1], color="0.9", zorder=0)
ax.text(0.73, 2e-11, "Pc maximum\n$\\sigma=d/\\sqrt{2}$", fontsize=9)
ax.text(1.6, 3e-9, "dilution region\n(Orrery flag:\n$\\sigma > 2d/\\sqrt{2}$)", fontsize=9)
ax.set_xlabel("Combined 1-sigma / miss distance, $\\sigma/d$")
ax.set_ylabel("$P_c$")
ax.set_ylim(1e-12, 1e-3)
ax.legend(frameon=False, fontsize=9, loc="upper right")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT, cj.pc_max_alfano(1.0, 0.01))
