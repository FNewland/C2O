"""Figure 11.2: RHCP gain of the EOSAT-1 two-patch pair over the body sphere,
splitter feed, Mollweide projection (latitude = elevation from the body X-Y plane, +Z up;
longitude = azimuth from +X).  Data: analysis/ch11_gain_maps.npz."""
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent; A = H.parents[1] / 'analysis'; OUT = H.parent / 'out'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8.5})
d = np.load(A / 'ch11_gain_maps.npz')
G = d['Gsp']
lat = np.pi / 2 - d['TH']; lon = d['PH']
gdb = 10 * np.log10(np.maximum(G, 1e-6))
fig = plt.figure(figsize=(7.0, 3.9)); ax = fig.add_subplot(111, projection='mollweide')
pc = ax.pcolormesh(lon, lat, np.clip(gdb, -25, 7), cmap='viridis', vmin=-25, vmax=7, shading='auto', rasterized=True)
cs = ax.contour(lon, lat, gdb, levels=[-23.0, 3.0], colors=['#ffffff', '#c55a11'], linewidths=[0.9, 1.2])
ax.grid(True, color='#ffffff', alpha=0.35, lw=0.5)
ax.set_xticklabels(['−150°', '−120°', '−90° (−Y)', '−60°', '−30°', '+X', '30°', '60°', '+90° (+Y)', '120°', '150°'], fontsize=6.5)
cb = fig.colorbar(pc, ax=ax, orientation='horizontal', fraction=0.05, pad=0.08, aspect=40)
cb.set_label('RHCP gain (dBic); orange contour 3.0 dBi (budget value), white −23 dBi (HIGH closes at Troll, 5°)', fontsize=7.5)
ax.text(0, np.radians(80), '+Z zenith', ha='center', color='w', fontsize=7.5)
ax.text(0, np.radians(-82), '−Z nadir', ha='center', color='w', fontsize=7.5)
fig.subplots_adjust(left=0.03, right=0.97, top=0.96, bottom=0.12)
fig.savefig(OUT / 'fig_s8_11_2_gain_map_splitter.png', dpi=200)
