"""ch14_decision_regions: matched-filter samples at Es/N0 = 12 dB (600 symbols) with minimum-distance regions."""
import numpy as np
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng = np.random.default_rng(3)
EsN0 = 10 ** (12 / 10); sig = np.sqrt(1 / (2 * EsN0)); N = 600
def const(name):
    if name == "BPSK": return np.array([-1, 1], complex)
    if name == "QPSK": return np.exp(1j * (np.pi / 4 + np.pi / 2 * np.arange(4)))
    if name == "8PSK": return np.exp(1j * np.pi / 4 * np.arange(8))
    a = np.array([-3, -1, 1, 3]); c = (a[:, None] + 1j * a[None, :]).ravel(); return c / np.sqrt(10)
fig, axs = plt.subplots(1, 4, figsize=(W, 1.3), gridspec_kw=dict(wspace=0.06))
fig.subplots_adjust(left=0.005, right=0.995, top=0.86, bottom=0.01)
for ax, name in zip(axs, ["BPSK", "QPSK", "8PSK", "16QAM"]):
    c = const(name); x = c[rng.integers(0, len(c), N)] + sig * (rng.normal(size=N) + 1j * rng.normal(size=N))
    L = 1.65
    if name == "BPSK": ax.axvline(0, color=INK, lw=0.7)
    elif name == "QPSK": ax.axvline(0, color=INK, lw=0.7); ax.axhline(0, color=INK, lw=0.7)
    elif name == "8PSK":
        for k in range(8):
            th = np.pi / 8 + k * np.pi / 4; ax.plot([0, 2 * np.cos(th)], [0, 2 * np.sin(th)], color=INK, lw=0.7)
    else:
        for v in (-2, 0, 2):
            ax.axvline(v / np.sqrt(10), color=INK, lw=0.7); ax.axhline(v / np.sqrt(10), color=INK, lw=0.7)
    ax.plot(x.real, x.imag, ".", color=TEAL, ms=1.3, alpha=0.75)
    ax.plot(c.real, c.imag, "o", color=MAG, ms=2.8)
    ax.set_xlim(-L, L); ax.set_ylim(-L, L); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for sp in ("top", "right"): ax.spines[sp].set_visible(True)
    for sp in ax.spines.values(): sp.set_linewidth(0.5); sp.set_color(GREY)
    ax.set_title(name, fontsize=8)
save(fig, "ch14_decision_regions")
