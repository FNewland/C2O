"""ch01_phasor_spectrum: real cosine vs complex exponential and their FFT spectra (Fig. 1.7).
1000-point FFT at 100 samples/s, as the caption states."""
import numpy as np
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
fs, N, f0 = 100, 1000, 5
t = np.arange(N)/fs
sigs = [np.cos(2*np.pi*f0*t), np.exp(2j*np.pi*f0*t)]
fig, axs = plt.subplots(2, 2, figsize=(W, 3.0), gridspec_kw={"width_ratios": [1.15, 1]})
fr = np.fft.fftshift(np.fft.fftfreq(N, 1/fs))
for k, s in enumerate(sigs):
    a = axs[k, 0]; tt = t[t <= 0.6]
    a.plot(tt, s.real[:len(tt)], color=TEAL, label="real part (I)")
    if k: a.plot(tt, s.imag[:len(tt)], color=MAG, label="imag. part (Q)")
    a.set_ylim(-1.5, 1.9 if k else 1.5); a.set_xlim(0, 0.6); a.set_yticks([-1, 0, 1])
    a.set_title("real: cos(2π·5t)" if k == 0 else "complex: exp(j2π·5t)")
    if k: a.legend(loc="upper center", ncol=2, fontsize=7, columnspacing=0.8, handlelength=1.2, borderaxespad=0.1); a.set_xlabel("time (s)")
    S = np.abs(np.fft.fftshift(np.fft.fft(s)))/N
    b = axs[k, 1]
    m = S > 0.01
    b.vlines(fr[m], 0, S[m], color=TEAL, lw=1.3); b.plot(fr[m], S[m], "o", color=TEAL, ms=3.5)
    b.axhline(0, color=TEAL, lw=1.3)
    b.set_xlim(-12, 12); b.set_ylim(0, 1.15); b.set_yticks([0, 0.5, 1.0]); b.set_ylabel("amplitude")
    b.set_title("two lines, at ±5 Hz" if k == 0 else "one line, at +5 Hz")
    if k: b.set_xlabel("frequency (Hz)")
save(fig, "ch01_phasor_spectrum")
