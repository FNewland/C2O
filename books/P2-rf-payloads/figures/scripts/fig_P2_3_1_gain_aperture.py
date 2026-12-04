"""Fig 3.3 -- aperture-limited gain G = 4 pi eta A / lambda^2 versus aperture area at
payload frequencies (aperture efficiency 0.6), with the faces of EOSAT-1 and two example
apertures marked (ICEYE-class SAR panel from EOP-ICEYE; 0.1 m radiometer reflector what-if)."""
import math

import matplotlib.pyplot as plt
import numpy as np

import p2style as S

S.apply()
C = 299792458.0
A = np.logspace(-4, 1.2, 200)
fig, ax = plt.subplots(figsize=(7.0, 4.2))
cols = [S.COL["grey"], S.COL["purple"], S.COL["blue"], S.COL["green"], S.COL["orange"]]
for (f, lab), c in zip(((161.975e6, "162 MHz (AIS)"), (1.09e9, "1090 MHz (ADS-B)"), (2.2e9, "2.2 GHz (S-band)"),
                        (9.65e9, "9.65 GHz (X-band SAR)"), (183.31e9, "183 GHz (radiometer)")), cols):
    G = 10 * np.log10(0.6 * 4 * np.pi * A / (C / f) ** 2)
    ax.plot(A, G, color=c, label=lab)
pts = [(0.0226, "±Z face\n100×226 mm", 2.2e9), (0.0827, "±X face\n226×366 mm", 2.2e9),
       (1.28, "ICEYE-class panel\n3.2×0.4 m", 9.65e9), (math.pi * 0.05 ** 2, "0.1 m reflector", 183.31e9)]
for a, lab, f in pts:
    g = 10 * math.log10(0.6 * 4 * math.pi * a / (C / f) ** 2)
    ax.plot(a, g, "o", color=S.COL["ink"], ms=4)
    ax.annotate(lab, xy=(a, g), xytext=(a * 1.5, g - 7), fontsize=7.2, arrowprops=dict(arrowstyle="-", lw=0.5))
ax.axhspan(-5, 2.2, color=S.COL["band"], zorder=0)
ax.text(1.5e-4, 0.4, "wire antennas (no aperture law): about 0-2 dBi", fontsize=7.4, color=S.COL["blue"])
ax.set_xscale("log"); ax.set_xlim(1e-4, 15); ax.set_ylim(-5, 60)
ax.set_xlabel("Aperture area (m²)"); ax.set_ylabel("Gain at 60 % aperture efficiency (dBi)")
ax.legend(fontsize=7.5, loc="upper left")
S.save(fig, "fig_P2_3_1_gain_aperture")
