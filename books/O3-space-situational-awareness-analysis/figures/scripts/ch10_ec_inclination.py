"""Ch10: casualty expectation E_c = A_c P_I vs orbit inclination for rocket bodies of
1, 4 and 21 t (A_c = 0.10 m^(2/3) per class rocket_body, band 0.06-0.16) using
orrery.risk.ground.casualty and the shipped population vector (coarse PLACEHOLDER,
not GPW). Deterministic."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from orrery.risk.ground import casualty as cz

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch10_ec_inclination.pdf"
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
inc = np.arange(0.5, 100.0, 0.5)
P = np.array([cz.density_weighted(i) for i in inc])
fig, ax = plt.subplots(figsize=(6.0, 3.4))
for m, col, ls, mk in ((1000, "#0072B2", "-", "o"), (4000, "#D55E00", "--", "s"), (21000, "#000000", ":", "^")):
    a, lo, hi = cz.casualty_area_range(m, "rocket_body")
    ax.fill_between(inc, lo * P, hi * P, color=col, alpha=0.15, lw=0)
    ax.semilogy(inc, a * P, color=col, ls=ls, lw=1.6, marker=mk, markevery=25, ms=5,
                label=rf"rocket body {m/1000:g} t ($A_c$ = {a:.0f} m$^2$)")
ax.axhline(1e-4, color="#CC79A7", lw=1.0, ls="-.")
ax.text(2, 1.15e-4, "1 in 10,000", color="0.25", fontsize=9)
ax.set_ylim(1e-5, 5e-2)
ax.set_xlabel("Inclination (deg)")
ax.set_ylabel(r"$E_c$ (expected casualties)")
ax.grid(True, which="major", color="0.9", lw=0.5)
ax.legend(frameon=False, fontsize=9, loc="lower right")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)