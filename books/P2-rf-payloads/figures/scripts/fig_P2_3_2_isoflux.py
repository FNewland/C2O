"""Fig 3.2 -- isoflux requirement versus monopole patterns at 513 km.
(a) Gain an antenna would need, relative to its nadir gain, to equalise received power
    from nadir to the horizon (20 log d/h), and the +Z monopole's pattern relative to nadir+14.1.
(b) Received power from a Class A ship along the along-track cut (worst case for the +X monopole)
    with each antenna, selection diversity, and diversity with a vertical dipole on the ship.
Data: analysis/ch03_antennas.py (H1 link model)."""
import matplotlib.pyplot as plt
import numpy as np

import p2style as S

S.apply()
an = S.load_module("ch03_antennas")
z = np.load(S.ANALYSIS / "ch03_footprint.npz")
eta = z["etas"]
iso_req = 20 * np.log10(an.slant(np.radians(eta)) / an.H)
th = np.radians(180 - eta)
gz = an.G_PK + 20 * np.log10(np.maximum(np.abs(an.F_half(th)), 1e-5))
fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.7))
axs[0].plot(eta, iso_req, color=S.COL["ink"], label="isoflux requirement")
axs[0].plot(eta, gz, color=S.COL["blue"], label="+Z monopole gain (dBi)")
axs[0].plot(eta, np.full_like(eta, 0.0), color=S.COL["grey"], ls=":", label="0 dBi budget value")
axs[0].set_ylim(-15, 16); axs[0].set_xlim(0, 68)
axs[0].set_xlabel("Nadir angle at the satellite (deg)"); axs[0].set_ylabel("Gain (dB)")
axs[0].annotate(f"{an.R['isoflux_horizon_db']:.1f} dB at the limb", xy=(67.7, 14.1), xytext=(30, 13.5), fontsize=7.8,
                arrowprops=dict(arrowstyle="-", lw=0.6))
axs[0].legend(fontsize=7.4, loc="lower right"); axs[0].set_title("(a) Gain needed to equalise power", fontsize=9.5)
j0 = 0     # phi = 0 : along-track toward +X
for key, c, lab, ls in (("PR0", S.COL["grey"], "0 dBi (H1 budget)", ":"), ("PRX", S.COL["orange"], "+X monopole", "-"),
                        ("PRZ", S.COL["blue"], "+Z monopole", "-"), ("PRD", S.COL["ink"], "selection diversity", "-"),
                        ("PRDs", S.COL["green"], "diversity + ship dipole", "--")):
    axs[1].plot(eta, z[key][:, j0], color=c, ls=ls, label=lab)
axs[1].set_ylim(-125, -90); axs[1].set_xlim(0, 68)
axs[1].set_xlabel("Nadir angle, along-track cut (deg)"); axs[1].set_ylabel("Received power (dBm)")
axs[1].legend(fontsize=7.2, loc="lower left"); axs[1].set_title("(b) Received power, Class A ship", fontsize=9.5)
fig.tight_layout()
S.save(fig, "fig_P2_3_2_isoflux")
