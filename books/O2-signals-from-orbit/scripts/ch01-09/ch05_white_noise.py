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
rng = np.random.default_rng(5)
fs = 100e3; N0 = 0.1/fs  # var(I) = N0*fs/2 = 0.05 (sigma 0.22, as in rev 3)
n = 400_000
x = rng.normal(0, np.sqrt(N0*fs/2), n) + 1j*rng.normal(0, np.sqrt(N0*fs/2), n)
print("power / expected:", np.mean(np.abs(x)**2)/(N0*fs))
fig, axs = plt.subplots(1, 3, figsize=(W, 1.95))
t = np.arange(200)/fs*1e3
axs[0].plot(t, x[:200].real, color=TEAL, lw=0.7, label="I")
axs[0].plot(t, x[:200].imag, color=MAG, lw=0.7, alpha=0.7, label="Q")
axs[0].set_xlabel("time (ms)"); axs[0].set_ylabel("amplitude"); axs[0].set_title("Samples")
axs[0].set_ylim(-0.8, 1.1); axs[0].legend(loc="upper center", ncol=2, columnspacing=0.8, handlelength=1.0)
s = np.sqrt(N0*fs/2); a = np.linspace(-1.0, 1.0, 300)
axs[1].hist(x.real, bins=120, range=(-1.0, 1.0), density=True, color=TEAL, alpha=0.6, label="I samples")
axs[1].plot(a, np.exp(-a**2/(2*s*s))/np.sqrt(2*np.pi)/s, color=INK, lw=1.0, label="Gaussian,\nσ² = N0·fs/2")
axs[1].set_xlabel("amplitude"); axs[1].set_title("Histogram"); axs[1].set_ylim(0, 3.2)
axs[1].legend(loc="upper center", handlelength=1.0)
nf = 1024; seg = x[:(n//nf)*nf].reshape(-1, nf); w = np.hanning(nf)
P = np.mean(np.abs(np.fft.fftshift(np.fft.fft(seg*w, axis=1), axes=1))**2, 0)/(fs*np.sum(w**2))
f = np.fft.fftshift(np.fft.fftfreq(nf, 1/fs))/1e3
axs[2].plot(f, 10*np.log10(P/N0), color=TEAL, lw=0.6)
axs[2].axhline(0, color=INK, ls="--", lw=0.7); axs[2].text(-48, 1.3, "N0", fontsize=7.5)
axs[2].set_ylim(-6, 6); axs[2].set_xlabel("frequency (kHz)"); axs[2].set_ylabel("PSD (dB re N0)")
axs[2].set_title("Spectrum"); axs[2].set_xticks([-50, 0, 50])
save(fig, "ch05_white_noise")
