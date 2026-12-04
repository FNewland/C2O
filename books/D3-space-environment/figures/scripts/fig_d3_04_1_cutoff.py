"""Figure 4.1: vertical cutoff rigidity at 513 km, Pc = 16/L^2 GV (ECSS-E-ST-10-04 eq. B-14) with
McIlwain L from IRBEM (analysis/ch02_lmap513.npz written by fig_d3_02_2_lmap.py)."""
import json
import numpy as np
import matplotlib.pyplot as plt
from style_d3_ch01_04 import apply_style, save, C, ANALYSIS, coastlines

apply_style()
m = np.load(ANALYSIS / "ch02_lmap513.npz")
Cst = 16.0
L = np.where(np.isfinite(m["L"]), m["L"], 1e3)
Rc = Cst / L ** 2
fig, ax = plt.subplots(figsize=(7.4, 3.9))
cs = ax.contourf(m["lons"], m["lats"], Rc, levels=np.arange(0, 18, 1), cmap="YlGnBu")
cl = ax.contour(m["lons"], m["lats"], Rc, levels=[0.137, 0.445, 1, 5, 10], colors=C["ink"], linewidths=0.6)
ax.clabel(cl, fmt={0.137: "10 MeV p", 0.445: "100 MeV p", 1: "1 GV", 5: "5", 10: "10"}, fontsize=6.5)
coastlines(ax, color="#777777", lw=0.5)
ax.set_xlim(-180, 180); ax.set_ylim(-90, 90)
ax.set_xticks(range(-180, 181, 60)); ax.set_yticks(range(-90, 91, 30))
ax.set_xlabel("Longitude (°)"); ax.set_ylabel("Geodetic latitude (°)")
cb = fig.colorbar(cs, ax=ax, pad=0.02); cb.set_label("Vertical cutoff rigidity (GV)")
save(fig, "fig_d3_04_1_cutoff")
