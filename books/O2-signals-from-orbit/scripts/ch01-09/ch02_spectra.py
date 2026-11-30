"""ch02_spectra: simulated PSDs of five binary waveforms at the same bit rate Rb (Fig. 2.10).
BPSK with RRC beta 0.35 (span 16 symbols); CPFSK h 0.5 rect (MSK); GMSK BT 0.3; GFSK BT 0.5 h 0.5; CPFSK h 1 rect.
2^15 random bits, 32 samples/bit, Welch (Hann, 8192 points), each curve normalised to its own peak.
Re-simulation of the edition-1 figure (ch07_fm_cpm.py was not available); same waveforms and parameters."""
import numpy as np
from scipy import signal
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
rng = np.random.default_rng(7); sps = 32; Nb = 2**15
b = 2*rng.integers(0, 2, Nb) - 1
def rrc(beta, span, sps):
    t = np.arange(-span*sps/2, span*sps/2 + 1)/sps; h = np.zeros_like(t)
    for i, x in enumerate(t):
        if abs(x) < 1e-9: h[i] = 1 - beta + 4*beta/np.pi
        elif abs(abs(4*beta*x) - 1) < 1e-9: h[i] = beta/np.sqrt(2)*((1+2/np.pi)*np.sin(np.pi/(4*beta)) + (1-2/np.pi)*np.cos(np.pi/(4*beta)))
        else: h[i] = (np.sin(np.pi*x*(1-beta)) + 4*beta*x*np.cos(np.pi*x*(1+beta)))/(np.pi*x*(1-(4*beta*x)**2))
    return h
def gauss(BT, sps, span=4):
    t = np.arange(-span*sps, span*sps + 1)/sps; s = np.sqrt(np.log(2))/(2*np.pi*BT); g = np.exp(-t**2/(2*s**2)); return g/g.sum()
def cpfsk(h, BT=None):
    f = np.repeat(b, sps).astype(float)
    if BT: f = np.convolve(f, gauss(BT, sps), mode="same")
    ph = np.pi*h*np.cumsum(f)/sps
    return np.exp(1j*ph)
up = np.zeros(Nb*sps); up[::sps] = b
bpsk = np.convolve(up, rrc(0.35, 16, sps), mode="same")
waves = [("BPSK, RRC β 0.35", bpsk, GREY, "-"), ("MSK (h 0.5, rect)", cpfsk(0.5), ORANGE, "-."), ("GMSK BT 0.3", cpfsk(0.5, 0.3), MAG, "-"),
         ("GFSK BT 0.5, h 0.5 (G3RUH-like)", cpfsk(0.5, 0.5), TEAL, (0, (4, 1.5))), ("2-FSK h 1, rect", cpfsk(1.0), INK, (0, (1, 1.2)))]
# five series: line style varies as well as colour, so the plot reads in greyscale
fig, ax = plt.subplots(figsize=(W, 3.05))
for lab, x, c, ls in waves:
    f, P = signal.welch(x, fs=sps, nperseg=8192, return_onesided=False, scaling="density", detrend=False)
    f = np.fft.fftshift(f); P = np.fft.fftshift(P)
    ax.plot(f, 10*np.log10(P/P.max()), color=c, ls=ls, lw=0.9, label=lab)
ax.set_xlim(-2.5, 2.5); ax.set_ylim(-70, 3)
ax.set_xlabel("frequency (multiples of the bit rate Rb)"); ax.set_ylabel("PSD (dB re peak)")
ax.set_title("Same bit rate, five waveforms")
fig.legend(loc="outside lower center", ncol=2, fontsize=7.5, handlelength=1.6, columnspacing=1.2, labelspacing=0.3)
save(fig, "ch02_spectra")
