#!/usr/bin/env python3
"""Fig 6.2 -- convergence of the FD plate frequency with grid size against the closed form."""
import numpy as np
from _style_ch05_08 import plt, C, data, save

d = data("ch06_plates")
w = d["wing"]; f0 = w["f_ssss_closed"]
fig, ax = plt.subplots(figsize=(5.6, 3.4))
for lab, st, ref, col in (("wing panel SSSS", w["fd"], f0, C["blue"]),
                          ("wing panel SSSS + centre support", d["ritz_validation"]["ssss_centre_fd"],
                           d["ritz_validation"]["ssss_centre_ritz"], C["orange"])):
    h = 1 / (np.array(st["grids"]) + 1)
    err = np.abs(np.array(st["f"]) - ref) / ref * 100
    ax.loglog(h, err, "o-", color=col, label=lab)
hh = np.array([1 / 21, 1 / 81])
ax.loglog(hh, 0.16 * (hh / hh[0]) ** 2, color=C["grey"], ls=":", lw=1, label="slope 2 (O($h^2$))")
ax.set_xlabel("grid spacing h / plate width"); ax.set_ylabel("error against reference (%)")
ax.legend(fontsize=7.5)
ax.text(0.98, 0.04, "references: closed form (SSSS);\nRayleigh-Ritz, N = 14 (centre support)", transform=ax.transAxes,
        ha="right", fontsize=7, color=C["grey"])
save(fig, "fig_s1_06_2_fd_convergence")
