"""ch02_constellations: BPSK/QPSK/8PSK/16QAM, 1500 symbols, Es/N0 = 20 dB and 10 dB, unit mean symbol energy,
perfect carrier and timing (Fig. 2.8)."""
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
rng = np.random.default_rng(1)
def const(name):
    if name == "BPSK": return np.array([-1, 1], complex)
    if name in ("QPSK", "8PSK"):
        M = 4 if name == "QPSK" else 8; off = np.pi/4 if M == 4 else 0
        return np.exp(1j*(off + 2*np.pi*np.arange(M)/M))
    v = np.array([-3, -1, 1, 3]); c = (v[:, None] + 1j*v[None, :]).ravel(); return c/np.sqrt((abs(c)**2).mean())
names = ["BPSK", "QPSK", "8PSK", "16QAM"]
fig, axs = plt.subplots(2, 4, figsize=(W, 2.5), sharex=True, sharey=True)
for r, snr in enumerate((20, 10)):
    for c, nm in enumerate(names):
        C = const(nm); s = C[rng.integers(0, len(C), 1500)]
        n = np.sqrt(10**(-snr/10)/2)*(rng.normal(size=1500) + 1j*rng.normal(size=1500))
        y = s + n; a = axs[r, c]
        a.plot(y.real, y.imag, ".", ms=1.0, color=TEAL if r == 0 else MAG, alpha=0.7, rasterized=False)
        a.set_xlim(-1.7, 1.7); a.set_ylim(-1.7, 1.7); a.set_aspect("equal"); a.set_xticks([-1, 0, 1]); a.set_yticks([-1, 0, 1])
        if r == 0: a.set_title(nm, fontsize=8)
        if r == 1: a.set_xlabel("I")
    axs[r, 0].set_ylabel(f"SNR {snr} dB\nQ")
save(fig, "ch02_constellations")
