"""Ch02: secular J2 rates. (a) nodal regression rate against inclination for circular
orbits at four altitudes, with the sun-synchronous rate; (b) sun-synchronous inclination
against altitude (circular orbits). Analytic; deterministic.
Run from book/: python figures/scripts/ch02_j2_rates.py
"""
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch02_j2_rates.pdf"
MU, RE, J2 = 398600.4418, 6378.137, 1.08263e-3
SSO = 360.0 / 365.2422          # deg/day


def node_rate(h, inc_deg, e=0.0):
    a = RE + h
    n = np.sqrt(MU / a**3)
    p = a * (1 - e**2)
    return np.degrees(-1.5 * n * J2 * (RE / p) ** 2 * np.cos(np.radians(inc_deg))) * 86400


plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.4, 3.0), gridspec_kw={"width_ratios": [1.25, 1]})
inc = np.linspace(0, 180, 361)
for h, c, ls in [(400, "#0072B2", "-"), (550, "#D55E00", "--"), (800, "#009E73", "-."),
                 (1200, "#CC79A7", ":")]:
    a1.plot(inc, node_rate(h, inc), color=c, ls=ls, lw=1.5, label=f"{h} km")
a1.axhline(SSO, color="black", lw=0.8)
a1.text(3, SSO + 0.5, "sun-synchronous,\n+0.9856 deg/day", fontsize=8, va="bottom")
a1.axhline(0, color="0.6", lw=0.5)
a1.set_xlabel("Inclination (deg)")
a1.set_ylabel(r"$\dot\Omega$ (deg/day)")
a1.set_xlim(0, 180)
a1.legend(frameon=True, edgecolor="none", fontsize=8.5, title="Altitude", title_fontsize=8.5, loc="lower right", bbox_to_anchor=(1.0, 0.0), framealpha=0.95)
a1.grid(True, color="0.92", lw=0.5)
h = np.linspace(200, 6000, 400)
a = RE + h
n = np.sqrt(MU / a**3)
cosi = -np.radians(SSO) / 86400 / (1.5 * n * J2 * (RE / a) ** 2)
ok = np.abs(cosi) <= 1
a2.plot(h[ok], np.degrees(np.arccos(cosi[ok])), color="black", lw=1.5)
for hh in (500, 800):
    ii = np.degrees(np.arccos(-np.radians(SSO) / 86400 / (1.5 * np.sqrt(MU / (RE + hh) ** 3) * J2 * (RE / (RE + hh)) ** 2)))
    a2.plot(hh, ii, "o", color="#D55E00", ms=4)
    a2.annotate(f"{hh} km: {ii:.1f} deg", (hh, ii), xytext=(1500, 115 + (hh - 500) / 30),
                fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.5, color="0.4"))
a2.set_xlabel("Altitude, circular (km)")
a2.set_ylabel("Sun-synchronous inclination (deg)")
a2.grid(True, color="0.92", lw=0.5)
for ax, t in ((a1, "(a)"), (a2, "(b)")):
    ax.text(0.02, 0.97, t, transform=ax.transAxes, va="top", fontsize=10.5, fontweight="bold")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
