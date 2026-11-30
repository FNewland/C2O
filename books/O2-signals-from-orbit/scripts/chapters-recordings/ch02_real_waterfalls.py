"""ch02_real_waterfalls: waterfalls of the three recorded passes (time downwards, book convention), from the pre-computed
waterfall files (data/recordings/waterfalls/*_wf.npz: 1024-pt FFTs at 100 kS/s; 4096-pt at 20 kS/s for FUNcube-1)."""
from sfo_data import *
import matplotlib.pyplot as plt
from scipy.ndimage import uniform_filter
apply_style()
panels = [("tmicrosat", "T-MicroSat-2\n401.025 MHz", 30), ("canvas", "CANVAS\n437.25 MHz", 30),
          ("funcube", "FUNcube-1\n145.935 MHz", 6)]
fig, axs = plt.subplots(1, 3, figsize=(4.43, 2.75))
for ax, (n, title, span) in zip(axs, panels):
    d = np.load(WF + n + "_wf.npz")
    Z, f, t = d["Zdb"].astype(float), d["f"] / 1e3, d["t_wf"]
    Z = uniform_filter(Z, size=(3, 5 if span == 30 else 9))   # light 2-D smoothing for print
    m = np.abs(f) <= span
    ax.imshow(Z[:, m], origin="upper", aspect="auto", cmap="viridis", vmin=-2.5, vmax=5,
              extent=[f[m][0], f[m][-1], t[-1], t[0]], interpolation="nearest", rasterized=True)
    ax.set_title(title, fontsize=8, linespacing=1.15)
    ax.set_xlabel("offset (kHz)")
    ax.grid(False)
    ax.set_xticks([-span * 2 / 3, 0, span * 2 / 3] if span == 30 else [-5, 0, 5])
axs[0].set_ylabel("time (s)")
fig.tight_layout(w_pad=0.6)
save(fig, "ch02_real_waterfalls")
