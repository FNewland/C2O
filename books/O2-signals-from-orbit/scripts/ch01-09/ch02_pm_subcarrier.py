"""ch02_pm_subcarrier: PM by a BPSK-modulated (2 kBd) 16 kHz square-wave subcarrier at m = pi/4 and 1.2 rad (Fig. 2.13).
s = exp(j m d(t) sq(t)); carrier keeps cos^2 m of the power. Each curve normalised to its own carrier line."""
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
fs = 512000; Rs = 2000; fsc = 16000; Nsym = 4000
rng = np.random.default_rng(5)
d = np.repeat(2*rng.integers(0, 2, Nsym) - 1, fs//Rs)
t = np.arange(len(d))/fs
sq = np.sign(np.sin(2*np.pi*fsc*t + 1e-9))
fig, ax = plt.subplots(figsize=(W, 2.4))
nseg = 2**14
for m, col, lab in [(np.pi/4, TEAL, "m = π/4"), (1.2, MAG, "m = 1.2 rad")]:
    s = np.exp(1j*m*d*sq)
    segs = s[:len(s)//nseg*nseg].reshape(-1, nseg)
    P = (np.abs(np.fft.fftshift(np.fft.fft(segs, axis=1), axes=1))**2).mean(0)   # rectangular window: carrier stays in one bin
    f = np.fft.fftshift(np.fft.fftfreq(nseg, 1/fs))/1e3
    ax.plot(f, 10*np.log10(P/P.max()), color=col, lw=0.6, label=f"{lab}: carrier keeps cos²m = {100*np.cos(m)**2:.0f} % of the power")
    print(lab, "carrier fraction", np.cos(m)**2, "measured", abs(s.mean())**2)
ax.set_xlim(-60, 60); ax.set_ylim(-50, 2)
ax.set_xlabel("offset from carrier (kHz)"); ax.set_ylabel("dB re carrier line")
ax.set_title("PM by a BPSK-modulated 16 kHz square subcarrier")
fig.legend(loc="outside lower center", fontsize=7.5, handlelength=1.4, labelspacing=0.3)
save(fig, "ch02_pm_subcarrier")
