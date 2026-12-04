"""Figure 4.4: integral proton spectra outside the magnetosphere and orbit-averaged behind the
geomagnetic field for EOSAT-1: two-year 95 % solar-proton fluence (ESP model, ECSS-E-ST-10-04
Annex B.6, 2.0 active years) and GCR protons (force field, phi = 283 and 600 MV, Corti
et al. 2016 LIS) expressed as two-year fluence. Recomputed from analysis/ch04_cutoff_transmission.py."""
import numpy as np
import matplotlib.pyplot as plt
from style_d3_ch01_04 import apply_style, save, C, ANALYSIS
import ch04_cutoff_transmission as m
import json

apply_style()
R = json.loads((ANALYSIS / "ch04_cutoff_transmission.out.json").read_text())
d = np.load(ANALYSIS / "ch04_transmission.npz")
Tf = lambda r: np.interp(r, d["R"], d["T_eosat"], left=d["T_eosat"][0], right=1.0)
sh = R["shadow_factor"]
E = np.geomspace(10, 3000, 60)
J = m.esp_spectrum(R["active_years_2yr"], 0.95)[0]
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.loglog(E, J(E), color=C["orange"], label="SEP (ESP) 2-yr 95 %, outside")
ax.loglog(E, [m.transmitted_integral(J, Tf, e, shadow=sh) for e in E], color=C["orange"], ls="--",
          label="SEP (ESP) 2-yr 95 %, EOSAT-1 orbit average")
two = 2 * 365.25 * 86400
for phi, col in ((282.7, C["blue"]), (600.0, C["teal"])):
    g = np.load(ANALYSIS / f"ch04_gcr_phi{int(phi)}.npz")
    T, f = g["T"], g["f"]
    Rr = np.sqrt(T ** 2 + 2 * 0.938272 * T)
    jout = np.array([np.trapezoid(f[T >= e / 1000], T[T >= e / 1000]) for e in E]) * 4 * np.pi * 1e-4 * two
    jin = np.array([np.trapezoid((f * Tf(Rr))[T >= e / 1000], T[T >= e / 1000]) for e in E]) * 4 * np.pi * 1e-4 * two * sh
    ax.loglog(E, jout, color=col, label=f"GCR p, φ = {phi:.0f} MV, outside")
    ax.loglog(E, jin, color=col, ls="--", label=f"GCR p, φ = {phi:.0f} MV, orbit average")
ax.set_xlabel("Proton energy E (MeV)"); ax.set_ylabel("Two-year fluence > E (cm$^{-2}$)")
ax.set_ylim(1e5, 3e11)
ax.legend(fontsize=6.8)
save(fig, "fig_d3_04_4_spectra")
