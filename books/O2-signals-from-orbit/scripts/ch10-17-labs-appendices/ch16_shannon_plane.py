"""ch16_shannon_plane: Shannon bound Eb/N0 >= (2^eta - 1)/eta with three operating points at BER 1e-4."""
import numpy as np
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
eta = np.linspace(1e-3, 6, 500); eb = 10 * np.log10((2 ** eta - 1) / eta)
fig, ax = plt.subplots(figsize=(W, 2.5))
ax.plot(eb, eta, color=TEAL, label="Shannon: Eb/N0 ≥ (2^η − 1)/η")
ax.axvline(-1.59, color=INK, ls=":", lw=0.8)
ax.text(-1.35, 4.6, "no code can work\nleft of the curve", fontsize=7.5, color=MAG)
pts = [(8.4, 1.0, "uncoded BPSK", "right"), (3.52, 0.5, "K = 7 conv, soft", "left"), (2.1, 223 / 255 / 2, "RS + conv", "right")]
for x, y, lab, side in pts:
    ax.plot(x, y, "o", color=MAG, ms=4)
for x, y, lab, dx, dy, ha in ((8.4, 1.0, "uncoded BPSK", 0, 0.35, "center"), (3.52, 0.5, "K = 7 conv, soft", 0.25, 0.45, "left"),
                              (2.1, 0.437, "RS + conv", -0.25, -0.0, "right")):
    ax.text(x + dx, y + dy, lab, fontsize=7.5, ha=ha, va="center")
ax.text(10.9, 0.15, "all points at BER 0.0001", fontsize=7.5, ha="right", color=GREY)
ax.set_xlim(-2, 11); ax.set_ylim(0, 6)
ax.set_xlabel("Eb/N0 (dB)"); ax.set_ylabel("spectral efficiency η\n(bits per complex symbol)")
ax.legend(loc="upper left", bbox_to_anchor=(0.12, 1.0))
save(fig, "ch16_shannon_plane")
