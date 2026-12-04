"""Figure 4.3: LET in silicon versus energy per nucleon for protons and alphas (NIST PSTAR/ASTAR
electronic stopping) and for O and Fe by charge scaling of the proton curve at equal speed (
MeV/u; dotted: bare Z^2, solid: Barkas effective charge), with the 1 pC/um equivalent (96.5 MeV cm^2/mg). Data: analysis/ch04_let.npz."""
import numpy as np
import matplotlib.pyplot as plt
from style_d3_ch01_04 import apply_style, save, C, ANALYSIS

apply_style()
d = np.load(ANALYSIS / "ch04_let.npz")
fig, ax = plt.subplots(figsize=(6.4, 3.8))
Eu_p = d["Ep"] / 1.00728; Eu_a = d["Ea"] / 4.00151
ax.loglog(Eu_p, d["Sp"], color=C["blue"], label="p (PSTAR)")
ax.loglog(Eu_a, d["Sa"], color=C["green"], label="α (ASTAR)")
from ch04_let_spectra import zeff
m = Eu_p >= 0.3
for Z, lab, col in ((8, "O (Z$_{eff}^2$ × p)", C["purple"]), (26, "Fe (Z$_{eff}^2$ × p)", C["orange"])):
    ax.loglog(Eu_p[m], zeff(Z, Eu_p[m]) ** 2 * d["Sp"][m], color=col, label=lab)
    ax.loglog(Eu_p[m], Z ** 2 * d["Sp"][m], color=col, lw=0.6, ls=":")
ax.axhline(96.5, color=C["grey"], ls="--", lw=0.8)
ax.text(1.2, 110, "1 pC/µm", fontsize=7.5, color=C["grey"])
ax.set_xlim(0.3, 1e4); ax.set_ylim(1e-3, 300)
ax.set_xlabel("Energy per nucleon (MeV/u)"); ax.set_ylabel("LET in Si (MeV cm$^2$/mg)")
ax.legend(fontsize=7.5, ncol=2)
save(fig, "fig_d3_04_3_let")
