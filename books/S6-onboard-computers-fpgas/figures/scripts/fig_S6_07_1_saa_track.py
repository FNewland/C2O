#!/usr/bin/env python3
"""Fig 7.1 -- one day of EOSAT-1 ground track coloured by AP-8 MIN integral proton flux >10 MeV at
513 km (D3 analysis data/ch06_spectra.json, IRBEM run by D3). Shows the SAA concentration."""
import json
import numpy as np
from s6_ch05_08_style import apply, save, C
from ch05_08_common import D3
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

apply()
sp = json.loads((D3 / "data" / "ch06_spectra.json").read_text())
p = np.array(sp["series"]["p"])[sp["EP"].index(10.0)]
lat = np.array(sp["series"]["lat"]); lon = (np.array(sp["series"]["lon"]) + 180) % 360 - 180
fig, ax = plt.subplots(figsize=(6.8, 3.4))
quiet = p <= 0.1
ax.scatter(lon[quiet], lat[quiet], s=2, color=C["light"], label="flux ≤ 0.1 cm$^{-2}$ s$^{-1}$")
sc = ax.scatter(lon[~quiet], lat[~quiet], s=7, c=p[~quiet], cmap="viridis", norm=LogNorm(0.1, p.max()))
cb = fig.colorbar(sc, ax=ax, pad=0.01); cb.set_label("Proton flux > 10 MeV (cm$^{-2}$ s$^{-1}$)")
ax.plot([-110, 30, 30, -110, -110], [-55, -55, 10, 10, -55], color=C["red"], lw=0.8, ls="--")
ax.text(-108, 12, "SAA box used for the share", color=C["red"], fontsize=8)
ax.set_xlim(-180, 180); ax.set_ylim(-90, 90)
ax.set_xticks(range(-180, 181, 60)); ax.set_yticks(range(-90, 91, 30))
ax.set_xlabel("Longitude (deg)"); ax.set_ylabel("Latitude (deg)")
ax.legend(loc="lower left", fontsize=7, markerscale=3)
save(fig, "fig_S6_07_1_saa_track")
