"""Ch11: expected retirements over 5 years of the 40 catalogue-matched GPS satellites in
orbit and not retired in the author's live snapshot of 13 Nov 2026 (ages only, rounded
to 0.01 y; hard-coded so the script is self-contained), under Orrery's registry default
Weibull (k 2.5, lambda = 1.4 x 12 y) and two alternatives, with the 5-95 % band
(orrery.risk.core.forecast.expected_retirements). Deterministic."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from orrery.risk.core import forecast as fc

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch11_gps_retirements.pdf"
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
AGES = np.array([0.57, 0.79, 1.46, 1.91, 3.82, 5.41, 6.02, 6.37, 7.23, 7.89, 10.77, 11.04, 11.33, 11.64, 12.04,
                 12.28, 12.5, 12.73, 13.5, 14.11, 15.33, 16.47, 17.24, 17.64, 18.67, 18.9, 19.08, 19.99, 20.14,
                 21.13, 22.02, 22.39, 22.65, 22.9, 23.62, 23.79, 26.01, 26.33, 27.1, 29.31])
fig, ax = plt.subplots(figsize=(6.0, 3.4))
for (k, lam, lab), col, ls in zip(((2.5, 16.8, r"registry default $k=2.5$, $\lambda=16.8$ y"),
                                  (2.5, 30.0, r"$k=2.5$, $\lambda=30$ y"),
                                  (1.2, 40.0, r"$k=1.2$, $\lambda=40$ y")),
                                 ("#D55E00", "#0072B2", "#009E73"), ("-", "--", ":")):
    er = fc.expected_retirements(AGES, k, lam, 5.0, 0.25)
    t = np.r_[0, er["t_years"]]
    alive = len(AGES) - np.r_[0, er["expected_retired"]]
    lo = len(AGES) - np.r_[0, er["hi"]]
    hi = len(AGES) - np.r_[0, er["lo"]]
    ax.fill_between(t, lo, hi, color=col, alpha=0.15, lw=0)
    ax.plot(t, alive, color=col, ls=ls, lw=1.6, label=lab)
ax.axhline(24, color="0.3", lw=1.0, ls="-.")
ax.text(0.1, 24.6, "required: 24", fontsize=9, color="0.3")
ax.set_xlabel("Years from 13 Nov 2026 (no new launches)")
ax.set_ylabel("Expected satellites still working")
ax.set_ylim(10, 42)
ax.grid(True, color="0.9", lw=0.5)
ax.legend(frameon=False, fontsize=8.5, loc="lower left")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)