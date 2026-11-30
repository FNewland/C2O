"""appD_canvas_waterfall: the CANVAS pass (2 Aug 2026, 226 s), spectrogram in dB over the per-bin median.
Data: data/recordings/waterfalls/canvas_wf.npz (Zdb, t_wf, f; 1024-point FFT at 100 kS/s, 0 Hz = 437.25 MHz).
Book-wide waterfall convention (lead, 28 Nov): time runs down the y axis, frequency across x, viridis."""
from _sr1 import *
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
d = np.load(DATA + "/waterfalls/canvas_wf.npz")
Z = d["Zdb"].astype(np.float32); t = d["t_wf"]; f = d["f"] / 1000
print("Zdb percentiles 50/90/99/99.9:", np.percentile(Z, [50, 90, 99, 99.9]))
cmap = LinearSegmentedColormap.from_list("seriesblue", ["#ffffff", "#9fb8d3", COLORS["accent"], "#0b1f33"])
# pool for print: max over 6 rows in time (~0.95 s, so an 87 ms burst fills a cell), mean over 4 bins (390 Hz)
nt, nf = 6, 4
Z = Z[: Z.shape[0] // nt * nt].reshape(-1, nt, Z.shape[1]).max(1)
t = t[: t.size // nt * nt].reshape(-1, nt).mean(1)
Z = Z.reshape(Z.shape[0], -1, nf).mean(2); f = f.reshape(-1, nf).mean(1)
m = np.abs(f) <= 30
fig, ax = plt.subplots(figsize=(W, 3.2))
im = ax.pcolormesh(f[m], t, Z[:, m], cmap="viridis", vmin=0, vmax=15, shading="auto", rasterized=True)
ax.set_ylabel("time in recording (s)"); ax.set_xlabel("offset from 437.25 MHz (kHz)")
ax.set_xlim(-30, 30); ax.set_ylim(t[-1], 0); ax.grid(False)
cb = fig.colorbar(im, ax=ax, pad=0.02, fraction=0.05)
cb.set_label("dB over the per-bin median", fontsize=7.5); cb.ax.tick_params(labelsize=7.2); cb.outline.set_linewidth(0.5)
fig.tight_layout()
save(fig, "appD_canvas_waterfall")
