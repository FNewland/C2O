"""8-bit I/Q converter simulation (the rev 3 script is not available; same model rebuilt):
complex noise of rms sigma per rail (in ADC steps), a weak tone 20 dB below the noise, optionally a strong carrier
25 dB above the noise power; quantise to integer codes, clip to -128...127. 'SNR lost' = weak-tone SNR after the
ADC minus before it, measured with an FFT."""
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
rng = np.random.default_rng(3); N = 2**15; n = np.arange(N); w = np.hanning(N)
fw, fc = 0.1234, 0.31
def snr_loss(sig, carrier):
    noise = sig*(rng.normal(size=N) + 1j*rng.normal(size=N))
    Pn = 2*sig**2
    x = noise + np.sqrt(Pn*0.01)*np.exp(2j*np.pi*fw*n)
    if carrier: x = x + np.sqrt(Pn*10**2.5)*np.exp(2j*np.pi*fc*n)
    q = np.clip(np.floor(x.real + 0.5), -128, 127) + 1j*np.clip(np.floor(x.imag + 0.5), -128, 127)
    def snr(y):
        S = np.abs(np.fft.fft(y*w))**2; k = int(round(fw*N)); sigp = S[k-2:k+3].sum()
        nb = np.r_[S[k-400:k-20], S[k+20:k+400]].mean()*5; return sigp/nb
    return 10*np.log10(snr(q)/snr(x))
sig = np.logspace(np.log10(0.15), np.log10(50), 40)
lo = np.array([np.mean([snr_loss(s, False) for _ in range(3)]) for s in sig])
hi = np.array([np.mean([snr_loss(s, True) for _ in range(3)]) for s in sig])
ok = sig[hi > -1]; print("carrier case: loss < 1 dB for sigma %.2f ... %.2f steps" % (ok.min(), ok.max()))
fig, axs = plt.subplots(1, 2, figsize=(W, 2.65))
ax = axs[0]; ax.semilogx(sig, lo, color=TEAL, label="noise + weak signal")
ax.semilogx(sig, hi, color=MAG, label="plus a carrier 25 dB above the noise")
ax.axvline(0.58, color=INK, lw=0.6, ls=":"); ax.text(0.65, -9.5, "0.58: a real\ncapture with\ngain off", fontsize=7)
ax.set_ylim(-16, 1.5); ax.set_xlabel("noise rms per rail (steps)\n← less RF gain   more →"); ax.set_ylabel("weak-signal SNR lost (dB)")
ax.set_title("8-bit ADC: gain")
ax = axs[1]; codes = np.arange(-12, 13)
for s, c, lab, off in ((0.58, GREY, "0.58 steps rms", -0.2), (4, TEAL, "4 steps rms", 0.2)):
    x = np.floor(s*rng.normal(size=200000) + 0.5); h = np.array([(x == k).mean() for k in codes])
    ax.bar(codes + off, h, 0.4, color=c, label=lab)
    if s == 0.58: print("three codes:", h[11:14].sum())
ax.set_xlabel("ADC code (I rail)"); ax.set_ylabel("fraction of samples"); ax.set_title("Codes in use"); ax.set_ylim(0, 0.8); ax.set_yticks([0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
ax.legend(loc="upper right", fontsize=7, handlelength=1.0, borderaxespad=0.1)   # headroom above the 0.61 bar keeps the legend clear of it
fig.legend(*axs[0].get_legend_handles_labels(), loc="outside lower center", ncol=2, fontsize=7, handlelength=1.2)
save(fig, "ch08_gain_staging")
