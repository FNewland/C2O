"""Ch05: latitude crowding. Spatial density of a circular-orbit family relative to a
uniform shell, rho(phi) = 2 / (pi sqrt(sin^2 i - sin^2 phi)) (Kessler 1981), for Starlink
(53 deg), OneWeb (87.9 deg), sun-synchronous (97.6 deg) and Cosmos derelicts (82.5 deg).
Analytic; deterministic. Run from book/: python figures/scripts/ch05_latitude.py"""
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch05_latitude.pdf"
fams = [(53.0, "53$^\\circ$ (Starlink)", "#0072B2", "-"), (82.5, "82.5$^\\circ$ (Cosmos derelicts)", "#D55E00", "--"),
        (87.9, "87.9$^\\circ$ (OneWeb)", "#009E73", "-."), (97.6, "97.6$^\\circ$ (sun-synchronous)", "#CC79A7", ":")]
fig, ax = plt.subplots(figsize=(6.5, 3.3))
for i, lab, c, ls in fams:
    reach = min(i, 180 - i)
    phi = np.linspace(-reach, reach, 20001)[1:-1]
    s = np.sin(np.radians(i)) ** 2 - np.sin(np.radians(phi)) ** 2
    ax.plot(phi, 2 / (np.pi * np.sqrt(s)), color=c, ls=ls, lw=1.6, label=lab)
ax.axhline(1.0, color="0.4", lw=0.8)
ax.text(-88, 1.08, "uniform shell", fontsize=9, color="0.3")
ax.set_xlim(-90, 90)
ax.set_ylim(0, 6)
ax.set_xlabel("Latitude $\\phi$ (deg)")
ax.set_ylabel("Density relative to uniform shell")
ax.legend(frameon=False, fontsize=9, loc="upper center", ncol=2)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
