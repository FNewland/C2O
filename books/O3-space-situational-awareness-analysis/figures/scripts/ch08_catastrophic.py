"""Ch08: the 40 J/g catastrophic threshold of the NASA standard breakup model: smallest
projectile mass that breaks up a target of given mass at 1, 3, 7 and 10 km/s, with the
species masses used by Orrery's source-sink model. Analytic; deterministic.
Run from book/: python figures/scripts/ch08_catastrophic.py"""
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch08_catastrophic.pdf"
mt = np.logspace(-1, 4.3, 200)                     # kg
fig, ax = plt.subplots(figsize=(6.5, 3.6))
for v, c, ls in [(1, "#D55E00", "--"), (3, "#009E73", "-."), (7, "#0072B2", "-"), (10, "k", ":")]:
    mp = 2 * 40e3 * mt / (v * 1e3) ** 2          # 0.5 mp v^2 / mt = 40 J/g = 4e4 J/kg
    ax.loglog(mt, mp, color=c, ls=ls, lw=1.6, label=f"{v} km/s")
for m, lab in [(0.2, "fragment\n0.2 kg"), (5, "CubeSat\n~5 kg"), (800, "Starlink\nV2 Mini\n~800 kg"), (9000, "SL-16\n~9 t")]:
    ax.axvline(m, color="0.6", lw=0.7)
    ax.text(m * 1.08, 3e-5, lab, fontsize=8, color="0.25")
ax.axhline(0.2, color="0.6", lw=0.7, ls=(0, (4, 3)))
ax.text(0.12, 0.26, "0.2 kg fragment as projectile", fontsize=8, color="0.25")
ax.set_xlabel("Target mass $m_t$ (kg)")
ax.set_ylabel("Projectile mass for a catastrophic\nbreakup, $m_p$ (kg)")
ax.set_ylim(1e-5, 1e3)
ax.legend(title="Impact speed", frameon=False, fontsize=9, title_fontsize=9, loc="upper left")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
