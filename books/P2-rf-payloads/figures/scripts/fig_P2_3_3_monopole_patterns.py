"""Fig 3.1 -- gain of the two E2 monopoles over the EOSAT-1 footprint (513 km),
modelled as half-wave-dipole-shaped radiators along +X and +Z, and their selection-diversity
combination. Polar plot: radius = ground range, angle = azimuth from the velocity (+X)
direction. Data: analysis/ch03_antennas.py."""
import math

import matplotlib.pyplot as plt
import numpy as np

import p2style as S

S.apply()
an = S.load_module("ch03_antennas")
z = np.load(S.ANALYSIS / "ch03_footprint.npz")
eta = np.radians(z["etas"]); phi = np.radians(z["phis"])
a_s = an.RE + an.H
lam = np.arcsin(np.clip(a_s / an.RE * np.sin(eta), -1, 1)) - eta    # Earth central angle
gr = an.RE * lam
PR0 = z["PR0"]
GX, GZ, GD = z["PRX"] - PR0, z["PRZ"] - PR0, z["PRD"] - PR0
fig, axs = plt.subplots(1, 3, figsize=(9.6, 3.6), subplot_kw={"projection": "polar"})
levels = np.arange(-12, 3.01, 1.5)
for ax, G, t in zip(axs, (GX, GZ, GD), ("Monopole along +X", "Monopole along +Z", "Selection diversity")):
    PH, GR = np.meshgrid(phi, gr, indexing="xy")
    cs = ax.contourf(PH, GR, np.clip(G, -12, 3),
                     levels=levels, cmap="cividis", extend="min")
    ax.set_title(t, pad=12)
    ax.set_rticks([1000, 2000]); ax.set_yticklabels(["1000 km", "2000 km"], fontsize=6.5)
    ax.set_xticks(np.radians([0, 90, 180, 270])); ax.set_xticklabels(["+X", "+Y", "-X", "-Y"], fontsize=7)
    ax.grid(color="white", lw=0.4, alpha=0.6)
cb = fig.colorbar(cs, ax=axs, orientation="horizontal", fraction=0.06, pad=0.14, shrink=0.6)
cb.set_label("Spacecraft antenna gain toward the ground point (dBi)")
S.save(fig, "fig_P2_3_3_monopole_patterns")
