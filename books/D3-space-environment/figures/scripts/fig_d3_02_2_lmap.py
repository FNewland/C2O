"""Figure 2.2: McIlwain L at 513 km (IRBEM, IGRF internal field, no external field),
with invariant-latitude 60 deg (L = 4) highlighted. Grid 2 x 2 deg.
Run: python3 figures/scripts/fig_d3_02_2_lmap.py"""
from datetime import datetime, timezone
import numpy as np
import matplotlib.pyplot as plt
from style_d3_ch01_04 import apply_style, save, C, ANALYSIS, coastlines
from ch01_04_common import irbem_Lm_B

apply_style()
lats = np.arange(-89, 90, 2.0); lons = np.arange(-179, 180, 2.0)
LO, LA = np.meshgrid(lons, lats)
t = [datetime(2026, 8, 20, 12, tzinfo=timezone.utc)] * LA.size
L, _, _ = irbem_Lm_B(t, LA.ravel(), LO.ravel(), np.full(LA.size, 513.0))
L = L.reshape(LA.shape)
np.savez(ANALYSIS / "ch02_lmap513.npz", lats=lats, lons=lons, L=L)
fig, ax = plt.subplots(figsize=(7.4, 3.9))
tick = [1, 1.2, 1.5, 2, 3, 4, 6, 10, 20, 30]
lg = np.log10(np.clip(np.nan_to_num(L, nan=30), 0.95, 30))
cs = ax.contourf(LO, LA, lg, levels=np.linspace(np.log10(0.95), np.log10(30), 25), cmap="viridis")
c4 = ax.contour(LO, LA, np.nan_to_num(L, nan=50), levels=[1.2, 2, 4], colors=["white", "white", C["orange"]],
                linewidths=[0.6, 0.6, 1.4])
ax.clabel(c4, fmt={1.2: "L=1.2", 2: "L=2", 4: "L=4"}, fontsize=7)
coastlines(ax, color="#f0f0f0", lw=0.5)
ax.set_xlim(-180, 180); ax.set_ylim(-90, 90)
ax.set_xticks(range(-180, 181, 60)); ax.set_yticks(range(-90, 91, 30))
ax.set_xlabel("Longitude (°)"); ax.set_ylabel("Geodetic latitude (°)")
cb = fig.colorbar(cs, ax=ax, pad=0.02, ticks=np.log10(tick))
cb.ax.set_yticklabels([str(x) for x in tick]); cb.set_label("McIlwain L at 513 km")
save(fig, "fig_d3_02_2_lmap")
