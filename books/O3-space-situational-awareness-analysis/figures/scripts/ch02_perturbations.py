"""Ch02: order of magnitude of the accelerations acting on an Earth satellite against
altitude (after the classic figure in Montenbruck & Gill 2000, recomputed here).
Analytic, plus Orrery's shared density model (orrery.state.drag.density) for drag.
Deterministic. Run from book/: python figures/scripts/ch02_perturbations.py
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from orrery.state import drag

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch02_perturbations.pdf"
MU = 398600.4418e9          # m^3 s^-2
RE = 6378.137e3             # m
J = {2: 1.08263e-3, 3: -2.53e-6, 4: -1.62e-6}
MU_MOON, D_MOON = 4.9028e12, 384400e3
MU_SUN, D_SUN = 1.32712e20, 1.496e11
P_SUN, CR, AM, CD = 4.56e-6, 1.3, 0.01, 2.2    # N m^-2, -, m^2/kg, -

h_km = np.logspace(np.log10(200), np.log10(40000), 400)
r = RE + h_km * 1e3
v = np.sqrt(MU / r)
acc = {
    r"Central term $\mu/r^2$": MU / r**2,
    r"$J_2$": 3 * J[2] * MU * RE**2 / r**4,
    r"$J_3$": 4 * abs(J[3]) * MU * RE**3 / r**5,
    r"$J_4$": 5 * abs(J[4]) * MU * RE**4 / r**6,
    "Moon (tidal)": 2 * MU_MOON * r / D_MOON**3,
    "Sun (tidal)": 2 * MU_SUN * r / D_SUN**3,
    r"Radiation pressure, $A/m=0.01$": np.full_like(r, P_SUN * CR * AM),
}
hd = h_km[h_km <= 2000]
rd, vd = RE + hd * 1e3, np.sqrt(MU / (RE + hd * 1e3))
dmin = 0.5 * drag.density(hd, 70.0, 4.0) * vd**2 * CD * AM
dmax = 0.5 * drag.density(hd, 250.0, 15.0) * vd**2 * CD * AM

plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(6.3, 4.4))
styles = [("black", "-"), ("#0072B2", "-"), ("#0072B2", "--"), ("#0072B2", ":"),
          ("#CC79A7", "-."), ("#E69F00", "-."), ("#D55E00", "--")]
for (lab, a), (c, ls) in zip(acc.items(), styles):
    ax.loglog(h_km, a, color=c, ls=ls, lw=1.5, label=lab)
ax.fill_between(hd, dmin, dmax, color="#009E73", alpha=0.35, lw=0)
ax.loglog(hd, dmin, color="#009E73", lw=1.0)
ax.loglog(hd, dmax, color="#009E73", lw=1.0)
ax.text(215, 3e-10, "Drag, $A/m=0.01$\n(solar min to max)", color="#006B4F", fontsize=9)
for x, t in [(550, "550 km"), (20200, "GNSS"), (35786, "GEO")]:
    ax.axvline(x, color="0.7", lw=0.6, ls=":")
    ax.text(x * 1.03, 3e-11, t, fontsize=8, color="0.35", rotation=90, va="bottom")
ax.set_xlim(200, 40000)
ax.set_ylim(1e-11, 20)
ax.set_xlabel("Altitude (km)")
ax.set_ylabel(r"Acceleration (m s$^{-2}$)")
ax.grid(True, which="major", color="0.9", lw=0.5)
ax.legend(frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=4)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
