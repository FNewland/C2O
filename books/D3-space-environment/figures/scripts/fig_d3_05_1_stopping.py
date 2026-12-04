"""Figure 5.1: electronic stopping power (LET) in silicon for protons, alphas and electrons (NIST)."""
import numpy as np
import matplotlib.pyplot as plt
from _style_ch05_08 import setup, save, load
setup()
ch05 = load("ch05", "ch05_range_energy.py")
p, a, e = ch05.table("pstar", "Si"), ch05.table("astar", "Si"), ch05.table("estar", "Si")
fig, ax = plt.subplots(figsize=(6.4, 4.2))
ax.loglog(p.E, p.Se / 1000, label="protons, electronic (PSTAR)")
ax.loglog(a.E, a.Se / 1000, label="alpha particles, electronic (ASTAR)")
ax.loglog(e.E, e.Se / 1000, label="electrons, collision (ESTAR)")
Eb = np.logspace(np.log10(3), 3, 50)
ax.loglog(Eb, ch05.bethe_proton(Eb, "Si") / 1000, "k:", lw=1.2, label="Bethe formula, protons")
ax.set_xlim(1e-3, 1e3); ax.set_ylim(1e-3, 3)
ax.set_xlabel("Kinetic energy (MeV)"); ax.set_ylabel(r"LET in Si (MeV cm$^2$/mg)")
ax.legend(loc="lower left", fontsize=8.5)
save(fig, "fig_d3_05_1_stopping.png")
