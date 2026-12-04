#!/usr/bin/env python3
"""Fig 7.3 -- satellite ADS-B C/N versus slant range for 3 dBi and 11 dBi (data: ch07_adsb.json, H4)."""
import json
import numpy as np
import p2style as S
import matplotlib.pyplot as plt

S.apply()
d = json.load(open(S.ANALYSIS / "ch07_adsb.json"))
A, B = d["A_m2413"], d["B_whatif"]
r = np.linspace(400, 2700, 400)
fspl = 20 * np.log10(4 * np.pi * r * 1e3 * 1090e6 / 299792458.0)
fig, ax = plt.subplots(figsize=(6.8, 3.5))
for g, c, lab in ((11.0, S.COL["orange"], "11 dBi (ITU-R M.2413 case)"), (3.0, S.COL["blue"], "3 dBi nadir patch (EOSAT-1 what-if)")):
    ax.plot(r, A["eirp_dbm"] + g - fspl - A["noise_dbm"], color=c, label=lab)
ax.axhline(9.0, color=S.COL["ink"], lw=0.8, ls="--")
ax.text(2650, 9.4, "required C/(N+I) 9 dB", ha="right", fontsize=7.5)
ax.plot([500, 1500], [25.7, 16.2], "o", color=S.COL["orange"], mfc="white", label="M.2413 published points")
ax.axvline(B["d_max_km"], color=S.COL["blue"], lw=0.7, ls=":")
ax.text(B["d_max_km"] + 20, 26, f"{B['d_max_km']:.0f} km\n(elevation {B['el_min_deg']:.1f}°)", fontsize=7.2, color=S.COL["blue"])
ax.axvline(B["horizon_radius_km"] * 0 + 2608, color=S.COL["grey"], lw=0.7, ls=":")
ax.text(2590, 26, "EOSAT-1\nhorizon", ha="right", fontsize=7.2, color=S.COL["grey"])
ax.set_xlabel("Slant range (km)"); ax.set_ylabel("C/N in 2.6 MHz (dB)")
ax.set_xlim(400, 2700); ax.set_ylim(0, 30)
ax.legend(fontsize=7.5, loc="lower left")
fig.tight_layout()
S.save(fig, "fig_P2_7_3_adsb_cn")
