"""Figure 6.2: shielding seen from the EOSAT-1 OBC (areal density per direction, mm Al-eq)."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from _style_ch05_08 import setup, save, ANA
setup()
a = np.load(ANA / "data" / "ch06_sector_sigma.npy")
d, sig = a[:, :3], a[:, 3] / 0.270
lon = np.degrees(np.arctan2(d[:, 1], d[:, 0])); lat = np.degrees(np.arcsin(d[:, 2]))
fig, ax = plt.subplots(figsize=(7.0, 3.8))
sc = ax.scatter(lon, lat, c=sig, s=6, cmap="viridis", norm=LogNorm(1.5, 100))
cb = fig.colorbar(sc, ax=ax, pad=0.02); cb.set_label("Shield along ray (mm Al-eq)")
ax.set_xlabel("Azimuth from +X towards +Y (deg)"); ax.set_ylabel("Elevation towards +Z (deg)")
ax.set_xlim(-180, 180); ax.set_ylim(-90, 90); ax.grid(False)
for x, t in ((0, "+X"), (90, "+Y"), (-90, "-Y"), (180, "-X")):
    ax.text(x if x != 180 else 165, 3, t, ha="center", fontsize=9, color="w" if t != "-X" else "k")
bb = dict(fc="white", ec="none", alpha=0.8, pad=1.5)
ax.text(0, 78, "+Z (zenith)", ha="center", fontsize=9, bbox=bb); ax.text(0, -82, "-Z (imager)", ha="center", fontsize=9, bbox=bb)
save(fig, "fig_d3_06_2_sectors.png")
