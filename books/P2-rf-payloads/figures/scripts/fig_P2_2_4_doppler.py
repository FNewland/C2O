"""Fig 2.4 -- Doppler shift and Doppler rate at 161.975 MHz through EOSAT-1 passes of
different maximum elevation (non-rotating Earth), with an SGP4 pass over 60 N 20 W
(Earth rotation included). Data: analysis/ch02_doppler.py."""
import matplotlib.pyplot as plt
import numpy as np

import p2style as S

S.apply()
dp = S.load_module("ch02_doppler")
z = np.load(S.ANALYSIS / "ch02_doppler_curves.npz")
f = dp.FREQS["ais"]; C = dp.C
fig, axs = plt.subplots(1, 2, figsize=(8.0, 3.6))
cols = {90: S.COL["blue"], 60: S.COL["green"], 30: S.COL["orange"], 10: S.COL["purple"]}
for me, c in cols.items():
    t = z[f"t_{me}"]; rd = z[f"rd_{me}"]; rdd = z[f"rdd_{me}"]
    axs[0].plot(t / 60, -rd * f / C / 1e3, color=c, label=f"max elev. {me}°")
    axs[1].plot(t / 60, -rdd * f / C, color=c)
axs[0].plot(z["sgp4_t"] / 60, -z["sgp4_rd"] * f / C / 1e3, color=S.COL["ink"], ls="--", lw=1.1,
            label=f"SGP4, 60°N 20°W ({dp.R['sgp4']['best_pass_max_elev_deg']:.0f}°)")
axs[0].set_xlabel("Time from closest approach (min)"); axs[0].set_ylabel("Doppler shift at 161.975 MHz (kHz)")
axs[1].set_xlabel("Time from closest approach (min)"); axs[1].set_ylabel("Doppler rate (Hz/s)")
axs[0].axhline(12.5, color=S.COL["grey_l"], lw=0.8); axs[0].axhline(-12.5, color=S.COL["grey_l"], lw=0.8)
axs[0].set_ylim(-5, 5)
axs[0].legend(fontsize=7.2, loc="upper right")
axs[1].set_ylim(-60, 2)
fig.tight_layout()
S.save(fig, "fig_P2_2_4_doppler")
