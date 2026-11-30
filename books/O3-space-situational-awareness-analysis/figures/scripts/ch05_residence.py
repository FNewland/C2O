"""Ch05: share of each orbit spent in 25 km altitude bands for an eccentric orbit
(perigee 400 km, apogee 1200 km): Orrery's band fractions (orrery.risk.core.flux.
residence_fractions) against the analytic radial density from Kepler's equation.
Analytic; deterministic. Run from book/: python figures/scripts/ch05_residence.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down
from orrery.risk.core import flux as fx

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch05_residence.pdf"
RE = fx.RE
hp, ha = 400.0, 1200.0
a = RE + 0.5 * (hp + ha)
e = (ha - hp) / (2 * a)
edges = np.arange(200.0, 2000.0 + 1e-9, 25.0)
R = fx.residence_fractions([a], [e], edges)[0]          # (len(edges)+1,)
lo = np.concatenate([[0.0], edges])
hi = np.concatenate([edges, [np.inf]])
mask = (lo >= hp - 50) & (hi <= ha + 50)
r = np.linspace(RE + hp + 1e-3, RE + ha - 1e-3, 4000)
dens = r / (np.pi * a * np.sqrt((a * e) ** 2 - (r - a) ** 2))   # per km
fig, ax = plt.subplots(figsize=(6.5, 3.2))
ax.bar(lo[mask], R[mask] / 25.0, width=25.0, align="edge", color="#9ecae1", edgecolor="#08519c",
       label="Orrery band fraction / band width")
ax.plot(r - RE, dens, color="#000000", lw=1.5, ls="--", label=r"analytic $p(r)=r/(\pi a\sqrt{a^2e^2-(r-a)^2})$")
ax.set_xlabel("Altitude (km)")
ax.set_ylabel("Time fraction per km (km$^{-1}$)")
ax.set_xlim(350, 1250)
ax.set_ylim(0, 0.006)
ax.legend(frameon=False, fontsize=9, loc="upper center")
ax.text(420, 0.0052, f"perigee {hp:.0f} km, apogee {ha:.0f} km\n$e$ = {e:.3f}", fontsize=9)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT, "sum of fractions", R.sum())
