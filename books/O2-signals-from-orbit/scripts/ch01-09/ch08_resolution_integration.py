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
rng = np.random.default_rng(7); fs = 1000; N = 16384; n = np.arange(N)
a = np.sqrt(0.01)   # each tone 20 dB below the (unit) complex noise power
x = (rng.normal(size=N) + 1j*rng.normal(size=N))/np.sqrt(2) + a*np.exp(2j*np.pi*100*n/fs) + a*np.exp(2j*np.pi*104*n/fs + 1j)
def psd(seg):
    w = np.hanning(len(seg)); S = np.abs(np.fft.fft(seg*w))**2/(fs*np.sum(w**2)); f = np.fft.fftfreq(len(seg), 1/fs); return f, S
f1, S1 = psd(x[:256]); fa = f1
Sa = np.mean([psd(x[i*256:(i+1)*256])[1] for i in range(64)], 0)
fl, Sl = psd(x)
ref = np.median(Sa)
fig, axs = plt.subplots(1, 3, figsize=(W, 2.15), sharey=True)
for ax, (f, S), ttl in zip(axs, ((f1, S1), (fa, Sa), (fl, Sl)), ("N=256, 1 look\nΔf=3.9 Hz, noisy", "N=256, 64 looks\nΔf=3.9 Hz, smooth", "N=16384, 1 look\nΔf=0.06 Hz")):
    o = np.argsort(f); m = (f[o] > 78) & (f[o] < 127)
    ax.plot(f[o][m], 10*np.log10(S[o][m]/ref), color=TEAL, lw=0.6)
    for ft in (100, 104): ax.axvline(ft, color=MAG, lw=0.5, ls=":")
    ax.set_xlim(80, 125); ax.set_title(ttl, fontsize=7.5); ax.set_xlabel("frequency (Hz)"); ax.set_xticks([80, 100, 120])
axs[0].set_ylabel("power (dB)"); axs[0].set_ylim(-45, 25)
save(fig, "ch08_resolution_integration")
