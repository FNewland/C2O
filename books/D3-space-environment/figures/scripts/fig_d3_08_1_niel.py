"""Figure 8.1: NIEL in Si and GaAs for protons and electrons (ECSS-E-HB-10-12A Tables 8-10, worst-case)."""
import numpy as np
import matplotlib.pyplot as plt
from _style_ch05_08 import setup, save, load
setup()
m = load("ddd", "ch08_ddd_solar.py")
fig, ax = plt.subplots(figsize=(6.4, 4.2))
ax.loglog(m.NIEL_P_E, m.NIEL_P_SI, "o-", ms=3, label="protons in Si")
ax.loglog(m.NIEL_P_E, m.NIEL_P_GAAS, "s-", ms=3, label="protons in GaAs")
ax.loglog(m.NIEL_E_E, m.NIEL_E_SI, "o--", ms=3, label="electrons in Si")
ax.loglog(m.NIEL_E_E, m.NIEL_E_GAAS, "s--", ms=3, label="electrons in GaAs")
ax.set_xlabel("Kinetic energy (MeV)"); ax.set_ylabel(r"NIEL (MeV cm$^2$/g)")
ax.legend(fontsize=8.5)
save(fig, "fig_d3_08_1_niel.png")
