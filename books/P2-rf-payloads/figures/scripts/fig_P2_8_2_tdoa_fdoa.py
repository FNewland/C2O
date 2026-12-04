#!/usr/bin/env python3
"""Fig 8.2 -- TDOA hyperbolae and FDOA isodops on the ground for EOSAT-1 and a twin 100 km behind
(geometry of ch08_geoloc.py, SGP4 from orbit.yaml)."""
import math
import numpy as np
import p2style as S
import matplotlib.pyplot as plt
import ch05_orbit_util as u

S.apply()
g = S.load_module("ch08_geoloc")
lat0, lon0 = np.array(u.subpoint(((g.r_lead + g.r_trail) / 2)[None, :])).ravel()
la = np.linspace(lat0 - 12, lat0 + 12, 241)
lo = np.linspace(lon0 - 17, lon0 + 17, 241)
TD = np.zeros((la.size, lo.size)); FD = np.zeros_like(TD)
for i, a in enumerate(la):
    for j, b in enumerate(lo):
        TD[i, j], FD[i, j] = g.td_fd(a, b)
kx = 111.13 * math.cos(math.radians(lat0))
X, Y = np.meshgrid((lo - lon0) * kx, (la - lat0) * 111.13)
fig, ax = plt.subplots(figsize=(6.2, 5.2))
c1 = ax.contour(X, Y, TD * 1e6, levels=np.arange(-300, 301, 40), colors=S.COL["blue"], linewidths=0.8, linestyles="solid")
lv = np.linspace(np.percentile(FD, 2), np.percentile(FD, 98), 12)
lv = np.unique(np.round(lv, -1))
c2 = ax.contour(X, Y, FD, levels=lv, colors=S.COL["orange"], linewidths=0.8, linestyles="dashed")
ax.clabel(c1, fmt="%d µs", fontsize=6)
ax.clabel(c2, fmt="%d Hz", fontsize=6)
for r_, lab in ((g.r_lead, "EOSAT-1"), (g.r_trail, "twin")):
    sl, so = np.array(u.subpoint(r_[None, :])).ravel()
    ax.plot((so - lon0) * kx, (sl - lat0) * 111.13, "o", color=S.COL["ink"], ms=4)
    ax.text((so - lon0) * kx + 40, (sl - lat0) * 111.13, lab, fontsize=7.5)
em = g.EM2
ax.plot((em[1] - lon0) * kx, (em[0] - lat0) * 111.13, "*", color=S.COL["green"], ms=10)
ax.text((em[1] - lon0) * kx + 40, (em[0] - lat0) * 111.13 - 60, "emitter", fontsize=7.5, color=S.COL["green"])
ax.plot([], [], color=S.COL["blue"], lw=0.8, label="TDOA (µs)")
ax.plot([], [], color=S.COL["orange"], lw=0.8, ls="--", label="FDOA at 161.975 MHz (Hz)")
ax.set_xlabel("East (km)"); ax.set_ylabel("North (km)"); ax.set_aspect("equal")
ax.legend(fontsize=7.5, loc="lower left")
fig.tight_layout()
S.save(fig, "fig_P2_8_2_tdoa_fdoa")
