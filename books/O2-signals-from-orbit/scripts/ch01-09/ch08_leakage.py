# --- series style (Signals from Orbit, open space book series) ---
import os, sys, logging
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)   # silence DejaVu "semibold" fallback notes
sys.path.insert(0, "tools")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sfo_series_style import *          # Montserrat (+DejaVu fallback), series palette, print sizes
W = 4.43                                 # text width, in
OUT = os.path.dirname(os.path.abspath(__file__))
GREEN, BLUE = COLORS["accent_3"], COLORS["accent_4"]   # extra series colours (green, purple)
def setup():
    apply_style()
    plt.rcParams.update({"figure.constrained_layout.use": True, "figure.constrained_layout.h_pad": 0.03,
        "figure.constrained_layout.w_pad": 0.03, "axes.titlepad": 4, "axes.labelpad": 2,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.minor.size": 1.5, "ytick.minor.size": 1.5,
        "legend.handlelength": 1.6, "legend.borderaxespad": 0.3, "axes.titlecolor": INK})
def save(fig, name):
    fig.savefig(f"{OUT}/{name}.png", dpi=300)   # no bbox tight: keeps the exact 4.43 in width
    plt.close(fig)
setup()
# --- end series style ---
import numpy as np
setup()
N = 64; n = np.arange(N); P = 64*N
fig, axs = plt.subplots(1, 2, figsize=(W, 2.35), sharey=True)
for ax, k0, ttl in ((axs[0], 10, "Tone on bin 10"), (axs[1], 10.5, "Tone at bin 10.5")):
    x = np.exp(2j*np.pi*k0*n/N)
    for wv, c, lab in ((np.ones(N), MAG, "rectangular (no window)"), (np.hanning(N+1)[:N], TEAL, "Hann window")):
        Z = np.abs(np.fft.fft(x*wv, P)); Zb = np.abs(np.fft.fft(x*wv)); ref = Z.max()
        ax.plot(np.arange(P)/64, 20*np.log10(Z/ref + 1e-9), color=c, lw=0.8, label=lab)
        ax.plot(np.arange(N), 20*np.log10(Zb/ref + 1e-9), "o", color=c, ms=2.2)
    ax.set_xlim(0, 32); ax.set_ylim(-80, 3); ax.set_xlabel("frequency (DFT bins)"); ax.set_title(ttl)
axs[0].set_ylabel("magnitude (dB)")
fig.legend(*axs[0].get_legend_handles_labels(), loc="outside lower center", ncol=2, fontsize=7.5)
save(fig, "ch08_leakage")
