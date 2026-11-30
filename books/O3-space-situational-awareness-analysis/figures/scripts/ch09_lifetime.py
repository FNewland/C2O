"""Ch09: circular-orbit lifetime vs altitude under Orrery's sinusoidal solar cycle
(orrery.state.drag.lifetime_days_vec) for three ballistic coefficients, starting
13 Nov 2026, with the activity-scale band x0.7-x1.3 for BC = 100 kg/m^2. Deterministic."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from datetime import datetime, timezone
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from orrery.state import drag

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch09_lifetime.pdf"
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
t0 = datetime(2026, 11, 13, tzinfo=timezone.utc)
h = np.arange(250, 851, 25.0)
fig, ax = plt.subplots(figsize=(6.0, 3.6))
lo = drag.lifetime_days_vec(h, h, 100.0, t0, 1.3, 1000.0) / 365.25
hi = drag.lifetime_days_vec(h, h, 100.0, t0, 0.7, 1000.0) / 365.25
ax.fill_between(h, lo, hi, color="#999999", alpha=0.35, lw=0, label=r"BC 100, activity $\times$0.7 to $\times$1.3")
for bc, col, ls, mk in ((30, "#0072B2", "-", "o"), (100, "#000000", "--", "s"), (300, "#D55E00", ":", "^")):
    y = drag.lifetime_days_vec(h, h, bc, t0, 1.0, 1000.0) / 365.25
    ax.semilogy(h, y, color=col, ls=ls, lw=1.6, marker=mk, markevery=4, ms=5, label=rf"BC $={bc}$ kg m$^{{-2}}$")
for yr, lab in ((5, "5-year rule"), (25, "25-year guideline")):
    ax.axhline(yr, color="0.4", lw=0.8, ls="-.")
    ax.text(255, yr * 1.12, lab, fontsize=8.5, color="0.3")
ax.set_yscale("log")
ax.set_ylim(0.05, 1000)
ax.set_xlabel("Circular-orbit altitude (km)")
ax.set_ylabel("Lifetime (years)")
ax.grid(True, which="major", color="0.9", lw=0.5)
ax.legend(frameon=False, fontsize=9, loc="lower right")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)