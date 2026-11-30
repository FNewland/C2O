"""Ch10: time fraction per latitude band w_I(phi) for circular orbits of several
inclinations (orrery.risk.ground.casualty.latitude_weights) and the population per
unit area of each band from Orrery's shipped population vector
(orrery/data/pop_lat_0p5.json, a coarse PLACEHOLDER, not GPW). Deterministic."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from orrery.risk.ground import casualty as cz

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch10_latitude.pdf"
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
edges = np.arange(-90.0, 90.5, 0.5)
mid = (edges[:-1] + edges[1:]) / 2
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.4, 3.4), sharey=True, gridspec_kw={"width_ratios": [1.3, 1]})
for inc, col, ls in ((28.5, "#0072B2", "-"), (51.6, "#D55E00", "--"), (97.6, "#000000", ":")):
    w = cz.latitude_weights(inc, edges) / 0.5          # per degree
    a1.plot(w, mid, color=col, ls=ls, lw=1.5, label=rf"$I={inc}^\circ$")
a1.set_xlim(0, 0.06)
a1.set_xlabel(r"$w_I(\phi)$ (fraction of time per degree)")
a1.set_ylabel(r"Latitude $\phi$ (deg)")
a1.legend(frameon=False, fontsize=9, loc="lower right")
a1.grid(True, color="0.9", lw=0.5)
e, pop, dens, meta = cz.population_lat()
a2.plot(dens * 1e6, (e[:-1] + e[1:]) / 2, color="#009E73", lw=1.5)
a2.set_xlabel(r"People per km$^2$ of band (land + sea)")
a2.grid(True, color="0.9", lw=0.5)
a2.set_ylim(-90, 90)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)