"""Ch08: NASA standard breakup model cumulative fragment counts N(>Lc) (Johnson et al. 2001)
for catastrophic collisions of several total masses, a non-catastrophic collision and a
rocket-body explosion, from orrery.risk.environment.orbits_model. Analytic; deterministic.
Run from book/: python figures/scripts/ch08_sbm.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down
from orrery.risk.environment import orbits_model as om

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch08_sbm.pdf"
lc = np.logspace(-2, 0, 200)
fig, ax = plt.subplots(figsize=(6.5, 3.6))
for M, c, ls in [(10000, "#0072B2", "-"), (1500, "#D55E00", "--"), (260, "#009E73", "-.")]:
    ax.loglog(lc * 100, [om.sbm_collision_fragments(M, x) for x in lc], color=c, ls=ls, lw=1.6,
              label=f"catastrophic collision, $M$ = {M:,} kg")
ax.loglog(lc * 100, [om.sbm_collision_fragments(None, x, catastrophic=False, m_projectile_kg=0.2, v_kms=10.0) for x in lc],
          color="#CC79A7", ls=":", lw=1.8, label="non-catastrophic, 0.2 kg at 10 km/s ($M=m_pv^2$ = 20)")
ax.loglog(lc * 100, [om.sbm_explosion_fragments(x, 1.0) for x in lc], color="k", lw=1.2, label="explosion, $S$ = 1")
ax.axvline(10, color="0.5", lw=0.8)
ax.text(10.5, 2.0, "catalogue limit\n(~10 cm)", fontsize=9, color="0.3")
ax.set_xlabel("Characteristic length $L_c$ (cm)")
ax.set_ylabel("Fragments larger than $L_c$")
ax.set_ylim(1, 3e6)
ax.legend(frameon=False, fontsize=9)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT, [round(float(om.sbm_collision_fragments(M)), 0) for M in (10000, 1500, 260)],
      float(om.sbm_explosion_fragments(0.1)))
