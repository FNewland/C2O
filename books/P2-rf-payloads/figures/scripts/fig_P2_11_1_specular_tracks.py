"""Fig 11.3 -- specular-point tracks (incidence < 45 deg) under EOSAT-1 for one
orbit from the TLE epoch, with the sub-satellite track (ch11_gnssr.py)."""
from figstyle_ch09_12 import apply_style, save, load_json, C, GREY
import matplotlib.pyplot as plt
import numpy as np

apply_style()
d = load_json("ch11_gnssr.json")
sp = d["specular_points"]; sub = np.array(d["subtrack"])
fig, ax = plt.subplots(figsize=(7.0, 3.6))
lon = sub[:, 0].copy(); lat = sub[:, 1]
brk = np.where(np.abs(np.diff(lon)) > 180)[0]
for seg in np.split(np.arange(len(lon)), brk + 1):
    ax.plot(lon[seg], lat[seg], color=GREY, lw=1.0)
sc = ax.scatter([p["lon"] for p in sp], [p["lat"] for p in sp], c=[p["inc"] for p in sp], s=5,
                cmap="viridis", vmin=0, vmax=45, lw=0)
cb = fig.colorbar(sc, ax=ax); cb.set_label("Incidence angle (deg)")
ax.set_xlim(-180, 180); ax.set_ylim(-90, 90)
ax.set_xticks(range(-180, 181, 60)); ax.set_yticks(range(-90, 91, 30))
ax.set_xlabel("Longitude (deg)"); ax.set_ylabel("Latitude (deg)")
ax.grid(color="#e0e0e0", lw=0.5)
save(fig, "fig_P2_11_1_specular_tracks")
