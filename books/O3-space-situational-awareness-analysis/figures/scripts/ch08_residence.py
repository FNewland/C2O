"""Ch08: drag residence time of a circular object in each 50 km shell (years to cross the
shell) for ballistic coefficients 10, 60 and 100 kg/m^2 at low (F10.7 = 70) and high
(F10.7 = 200) solar activity, from orrery.risk.environment.orbits_model.residence_years
and the density model orrery.state.drag. Analytic; deterministic.
Run from book/: python figures/scripts/ch08_residence.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down
from orrery.risk.environment import orbits_model as om

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch08_residence.pdf"
edges = om.shell_edges(200.0, 1200.0, 50.0)
mid = 0.5 * (edges[:-1] + edges[1:])
fig, ax = plt.subplots(figsize=(6.5, 3.6))
for bc, c, mk in [(10, "#D55E00", "o"), (60, "#0072B2", "s"), (100, "#009E73", "^")]:
    for f, ls in [(70.0, "-"), (200.0, "--")]:
        t = om.residence_years(edges, bc, f)
        ax.semilogy(mid, t, color=c, ls=ls, marker=mk, ms=3.5, lw=1.3,
                    label=f"BC {bc} kg/m$^2$, $F_{{10.7}}$ = {f:.0f}")
ax.set_xlabel("Shell mid-altitude (km)")
ax.set_ylabel("Residence time in shell (years)")
ax.set_ylim(1e-3, 1e4)
ax.legend(frameon=False, fontsize=8, ncol=2)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
for bc in (10, 60, 100):
    print(bc, [f"{x:.3g}" for x in om.residence_years(edges, bc, 120.0)[[2, 6, 10, 14, 18]]], mid[[2, 6, 10, 14, 18]])
print("wrote", OUT)
