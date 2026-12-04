"""Figure 4.2: orbit-averaged geomagnetic transmission (fraction of time the vertical cutoff is
below the particle rigidity, Pc = 16/L^2) for EOSAT-1, quiet and storm-time, and a 513 km x 51.6 deg orbit; top axis in proton
energy. Earth shadowing (factor 0.686) not included in the curves.
Data: analysis/ch04_transmission.npz from analysis/ch04_cutoff_transmission.py."""
import numpy as np
import matplotlib.pyplot as plt
from style_d3_ch01_04 import apply_style, save, C, ANALYSIS

apply_style()
d = np.load(ANALYSIS / "ch04_transmission.npz")
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.semilogx(d["R"], d["T_eosat"], color=C["blue"], label="EOSAT-1 (TLE, 97.39°)")
ax.semilogx(d["R"], d["T_storm"], color=C["blue"], ls="--", label="EOSAT-1, storm-time cutoff (ECSS eq. B-15)")
ax.semilogx(d["R"], d["T_iss"], color=C["orange"], label="513 km, 51.6°")
ax.set_xlabel("Rigidity R (GV)"); ax.set_ylabel("Fraction of orbit with $R_c < R$")
ax.set_ylim(0, 1.02); ax.set_xlim(0.05, 20)
sec = ax.secondary_xaxis("top", functions=(lambda r: (np.sqrt(np.asarray(r) ** 2 + 0.938272 ** 2) - 0.938272) * 1000,
                                           lambda e: np.sqrt((np.asarray(e) / 1000) ** 2 + 2 * 0.938272 * np.asarray(e) / 1000)))
sec.set_xlabel("Proton kinetic energy (MeV)")
sec.set_xticks([10, 100, 1000, 10000])
ax.legend(loc="upper left")
save(fig, "fig_d3_04_2_transmission")
