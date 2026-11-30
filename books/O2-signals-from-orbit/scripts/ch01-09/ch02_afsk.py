"""ch02_afsk: Bell 202 AFSK 1200 (Fig. 2.12). Left: ten bits 1111111000, phase-continuous, 1 = 1200 Hz, 0 = 2200 Hz.
Right: audio spectrum of 20 000 random bits (Welch)."""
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
fs = 48000; sp = fs//1200
def afsk(bits):
    f = np.repeat(np.where(np.array(bits) == 1, 1200, 2200), sp)
    return np.cos(2*np.pi*np.r_[0, np.cumsum(f)[:-1]]/fs)
bits = [1]*7 + [0]*3
x = afsk(bits); t = np.arange(len(x))/fs*1e3
y = afsk(np.random.default_rng(3).integers(0, 2, 20000))
f, P = signal.welch(y, fs=fs, nperseg=4096)
fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.1), gridspec_kw={"width_ratios": [1.25, 1]})
a.plot(t, x, color=TEAL, lw=0.9)
for i, v in enumerate(bits):
    a.axvline(i*1e3/1200, color=LIGHT, lw=0.5); a.text((i + 0.5)*1e3/1200, 1.18, str(v), ha="center", fontsize=7.5)
a.set_ylim(-1.3, 1.45); a.set_xlabel("time (ms)"); a.set_yticks([-1, 0, 1]); a.grid(axis="x", visible=False)
a.set_title("1 = 1200 Hz, 0 = 2200 Hz")
b.plot(f, 10*np.log10(P/P.max()), color=MAG, lw=1.0)
b.set_xlim(0, 5000); b.set_ylim(-50, 3); b.set_xlabel("audio frequency (Hz)"); b.set_ylabel("dB")
b.set_xticks([0, 1000, 2000, 3000, 4000, 5000]); b.set_xticklabels(["0", "1k", "2k", "3k", "4k", "5k"])
b.set_title("Spectrum, random bits")
save(fig, "ch02_afsk")
