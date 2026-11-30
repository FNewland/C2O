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
fig, axs = plt.subplots(1, 2, figsize=(W, 2.2))
t = np.linspace(0, 0.6, 600); ax = axs[0]
ax.plot(t, np.cos(2*np.pi*5*t), color=TEAL, label="I = cos(2π·5t)"); ax.plot(t, np.sin(2*np.pi*5*t), color=MAG, label="Q = sin(2π·5t)")
ax.set_xlabel("time (s)"); ax.set_ylabel("amplitude"); ax.set_ylim(-1.15, 1.75); ax.set_title("One rotation, two views")
ax.legend(loc="upper center", ncol=1, fontsize=7, handlelength=1.2); ax.set_yticks([-1, 0, 1])
N = 64; fs = 64; n = np.arange(N); f = np.fft.fftshift(np.fft.fftfreq(N, 1/fs))
R = np.abs(np.fft.fftshift(np.fft.fft(np.cos(2*np.pi*5*n/fs))))/N; C = np.abs(np.fft.fftshift(np.fft.fft(np.exp(2j*np.pi*5*n/fs))))/N
ax = axs[1]
m1, s1, _ = ax.stem(f, R, linefmt=TEAL, markerfmt="o", basefmt=" "); plt.setp(m1, ms=3, color=TEAL); plt.setp(s1, lw=1.0)
m2, s2, _ = ax.stem(f, C, linefmt=MAG, markerfmt="s", basefmt=" "); plt.setp(m2, ms=3.5, color=MAG, mfc="none"); plt.setp(s2, lw=1.0, ls="--")
ax.set_xlim(-12, 12); ax.set_ylim(-0.03, 1.35); ax.set_xlabel("frequency (Hz)"); ax.set_ylabel("|DFT| / N"); ax.set_title("Spectra (64-point DFT)")
from matplotlib.lines import Line2D
ax.legend([Line2D([], [], color=TEAL, marker="o", ms=3), Line2D([], [], color=MAG, marker="s", mfc="none", ms=3.5, ls="--")],
          ["real cos: ±5 Hz", "I + jQ: +5 Hz only"], loc="upper left", fontsize=7, handlelength=1.4)
save(fig, "ch08_real_vs_complex")
