"""Figure 5.3: CSDA range of protons and electrons in aluminium (NIST PSTAR/ESTAR) with the EOSAT-1 wall."""
import numpy as np
import matplotlib.pyplot as plt
from _style_ch05_08 import setup, save, load
setup()
ch05 = load("ch05", "ch05_range_energy.py")
p, e = ch05.table("pstar", "Al"), ch05.table("estar", "Al")
fig, ax = plt.subplots(figsize=(6.4, 4.2))
ax.loglog(p.E, p.R / 2.70 * 10, label="protons (PSTAR)")
ax.loglog(e.E, e.R / 2.70 * 10, label="electrons (ESTAR)")
ax.axhline(2.5, color="0.3", ls="--", lw=1)
ax.text(0.012, 2.9, "EOSAT-1 wall, 2.5 mm Al [X-1]", fontsize=9, color="0.3")
for E, c in ((float(p.energy(0.675)), "C0"), (float(e.energy(0.675)), "C1")):
    ax.plot(E, 2.5, "o", color=c)
    ax.annotate(f"{E:.1f} MeV", (E, 2.5), textcoords="offset points", xytext=(6, -14), fontsize=9, color=c)
ax.set_xlim(0.01, 1000); ax.set_ylim(1e-4, 1e4)
ax.set_xlabel("Kinetic energy (MeV)"); ax.set_ylabel("CSDA range in aluminium (mm)")
ax.legend(loc="upper left")
save(fig, "fig_d3_05_3_range.png")
