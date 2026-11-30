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
rng = np.random.default_rng(11); fs = 1e6; N = 8192; n = np.arange(N); w = np.hanning(N)
def spec(x):
    S = np.abs(np.fft.fftshift(np.fft.fft(x*w)))**2; f = np.fft.fftshift(np.fft.fftfreq(N, 1/fs))/1e3; return f, 10*np.log10(S/S.max())
noise = lambda s: s*(rng.normal(size=N) + 1j*rng.normal(size=N))
tone = np.exp(2j*np.pi*150e3*n/fs)
fig, axs = plt.subplots(2, 2, figsize=(W, 3.6))
ax = axs[0, 0]; f, S = spec(tone + 0.056 + noise(0.003))
ax.plot(f, S, color=TEAL, lw=0.5); ax.annotate("DC spike\n(LO leakage,\nADC offset)", (-5, -25), xytext=(-90, -25), fontsize=7, ha="right", va="center", arrowprops=dict(arrowstyle="->", lw=0.6, relpos=(1, 0.5)))
ax.set_title("(a) DC spike"); ax.set_ylim(-90, 5); ax.set_xlim(-500, 500)
ax = axs[0, 1]; g, ph = 1.05, np.radians(3)
xi = np.cos(2*np.pi*150e3*n/fs); xq = g*np.sin(2*np.pi*150e3*n/fs + ph)
f, S = spec(xi + 1j*xq + noise(0.003)); k = np.argmin(abs(f+150)); print("image dB", S[k-3:k+4].max())
irr = 10*np.log10((1 + 2*g*np.cos(ph) + g*g)/(1 - 2*g*np.cos(ph) + g*g)); print("IRR theory", irr)
ax.plot(f, S, color=TEAL, lw=0.5); ax.annotate(f"image at −150 kHz,\n{irr:.0f} dB down", (-150, -31), xytext=(-480, -3), fontsize=7, va="top", arrowprops=dict(arrowstyle="->", lw=0.6, relpos=(0.6, 0)))
ax.set_title("(b) I/Q imbalance"); ax.set_ylim(-90, 5); ax.set_xlim(-500, 500)
ax = axs[1, 0]; fs2 = 8000; N2 = 16384; n2 = np.arange(N2); off = 2e-6*437.25e6; print("ref offset Hz", off)
x2 = np.exp(2j*np.pi*off*n2/fs2) + 0.02*(rng.normal(size=N2) + 1j*rng.normal(size=N2))
S2 = np.abs(np.fft.fftshift(np.fft.fft(x2*np.hanning(N2))))**2; f2 = np.fft.fftshift(np.fft.fftfreq(N2, 1/fs2))
ax.plot(f2, 10*np.log10(S2/S2.max()), color=TEAL, lw=0.4); ax.axvline(0, color=MAG, ls="--", lw=0.8)
ax.text(-60, -16, "where the\ncarrier\nshould be", fontsize=7, color=MAG, va="top", ha="right")   # left of the dashed line: clear of the spike
ax.annotate("+874 Hz:\n2 ppm at\n437 MHz", (off, -1), xytext=(1010, -8), fontsize=7, va="top", arrowprops=dict(arrowstyle="->", lw=0.6))
ax.set_xlim(-1500, 2000); ax.set_ylim(-75, 5); ax.set_title("(c) reference error"); ax.set_xlabel("frequency offset (Hz)")
ax = axs[1, 1]; A = 1.6; xin = A*tone + noise(0.003)
xc = np.clip(xin.real, -1, 1) + 1j*np.clip(xin.imag, -1, 1)
f, Sc = spec(xc); f, Su = spec(xin)
ax.plot(f, Su, color=TEAL, lw=0.5, alpha=0.8, label="not clipped"); ax.plot(f, Sc, color=MAG, lw=0.5, label="clipped at full scale")
ax.set_title("(d) clipping: new spurs"); ax.set_ylim(-90, 36); ax.set_yticks([-80, -60, -40, -20, 0]); ax.set_xlim(-500, 500)
ax.legend(loc="upper left", fontsize=7, handlelength=1.0, borderaxespad=0.1, labelspacing=0.2)   # headroom above 0 dB keeps the legend off the spurs
for a in (axs[0, 0], axs[1, 0]): a.set_ylabel("power (dB re peak)")
for a in (axs[0, 0], axs[0, 1], axs[1, 1]): a.set_xticks([-400, 0, 400])
for a in (axs[0, 0], axs[0, 1], axs[1, 1]): a.set_xlabel("frequency offset (kHz)")
save(fig, "ch08_artefacts")
