"""ch02_fm_spectrum: FM by a 1 kHz tone at beta = 0.5, 2, 5; line amplitudes by FFT (= |J_n(beta)|), Carson band shaded (Fig. 2.4)."""
import numpy as np
from scipy.special import jv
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
setup()
fs, fm = 64000, 1000; N = fs                     # 1 s -> 1 Hz bins, lines exactly on bins
t = np.arange(N)/fs
fig, axs = plt.subplots(1, 3, figsize=(W, 1.95), sharey=True)
for a, beta, col in zip(axs, (0.5, 2, 5), (TEAL, MAG, ORANGE)):
    s = np.exp(1j*beta*np.sin(2*np.pi*fm*t))     # complex baseband FM
    S = np.abs(np.fft.fft(s))/N; f = np.fft.fftfreq(N, 1/fs)
    n = np.arange(-9, 10); amp = S[(n*fm) % N]
    assert np.allclose(amp, np.abs(jv(n, beta)), atol=1e-9)
    B = 2*fm*(beta + 1)
    a.axvspan(-B/2000, B/2000, color=GREY, alpha=0.16, lw=0)
    a.vlines(n, 0, amp, color=col, lw=1.6)
    a.set_xlim(-9, 9); a.set_ylim(0, 1.0); a.set_xticks([-5, 0, 5])
    a.set_title(f"β = {beta}: Carson {B/1000:.0f} kHz", fontsize=7.5)
    a.set_xlabel("offset (kHz)")
axs[0].set_ylabel("line amplitude")
save(fig, "ch02_fm_spectrum")
print("carrier power fraction J0^2:", {b: round(jv(0, b)**2, 3) for b in (0.5, 2, 5)})
