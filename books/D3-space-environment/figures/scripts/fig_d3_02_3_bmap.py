"""Figure 2.3: IGRF-14 |B| at 513 km for 2026-08-20 with one day of the EOSAT-1 ground
track and the 23 uT SAA contour. Data: analysis/ch02_bmap513.npz and ch02_track_cache.npz
written by analysis/ch02_igrf_track.py (ppigrf IGRF-14; SGP4 on the orbit.yaml TLE).
Coastlines: Natural Earth 110 m (public domain)."""
import numpy as np
import matplotlib.pyplot as plt
from style_d3_ch01_04 import apply_style, save, C, ANALYSIS, coastlines

apply_style()
m = np.load(ANALYSIS / "ch02_bmap513.npz"); t = np.load(ANALYSIS / "ch02_track_cache.npz")
fig, ax = plt.subplots(figsize=(7.4, 3.9))
cs = ax.contourf(m["lons"], m["lats"], m["B"] / 1e3, levels=np.arange(18, 54, 2), cmap="viridis")
ax.contour(m["lons"], m["lats"], m["B"] / 1e3, levels=[23], colors="white", linewidths=1.2)
coastlines(ax, color="#f5f5f5", lw=0.5)
lon = t["lon"].copy(); lat = t["lat"]
br = np.where(np.abs(np.diff(lon)) > 180)[0] + 1
for seg_lon, seg_lat in zip(np.split(lon, br), np.split(lat, br)):
    ax.plot(seg_lon, seg_lat, color=C["orange"], lw=0.6)
ax.set_xlim(-180, 180); ax.set_ylim(-90, 90)
ax.set_xticks(range(-180, 181, 60)); ax.set_yticks(range(-90, 91, 30))
ax.set_xlabel("Longitude (°)"); ax.set_ylabel("Geodetic latitude (°)")
cb = fig.colorbar(cs, ax=ax, pad=0.02); cb.set_label("|B| at 513 km (µT)")
save(fig, "fig_d3_02_3_bmap")
