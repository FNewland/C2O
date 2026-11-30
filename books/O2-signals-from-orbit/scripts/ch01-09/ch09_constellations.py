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
rng = np.random.default_rng(9)
def psk(M, off=0): return np.exp(1j*(2*np.pi*np.arange(M)/M + off))
def qam(M):
    m = int(np.sqrt(M)); a = np.arange(m)*2 - (m-1); p = (a[:, None] + 1j*a[None, :]).ravel(); return p/np.sqrt(np.mean(abs(p)**2))
def apsk16(g=2.85):
    r1 = np.sqrt(16/(4 + 12*g*g)); r2 = g*r1
    return np.r_[r1*np.exp(1j*(np.pi/4 + np.pi/2*np.arange(4))), r2*np.exp(1j*(np.pi/12 + np.pi/6*np.arange(12)))]
cons = [("BPSK", psk(2), 10), ("QPSK", psk(4, np.pi/4), 13), ("8PSK", psk(8), 16), ("16QAM", qam(16), 18), ("16APSK", apsk16(), 18), ("64QAM", qam(64), 24)]
fig, axs = plt.subplots(2, 3, figsize=(W, 3.25))
for ax, (n, p, es) in zip(axs.ravel(), cons):
    p = p/np.sqrt(np.mean(abs(p)**2)); d = min(abs(a-b) for i, a in enumerate(p) for b in p[i+1:])
    s = p[rng.integers(0, len(p), 3000)] + np.sqrt(10**(-es/10)/2)*(rng.normal(size=3000) + 1j*rng.normal(size=3000))
    ax.plot(s.real, s.imag, ".", color=TEAL, ms=0.8, alpha=0.45); ax.plot(p.real, p.imag, ".", color=MAG, ms=3)
    ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.6, 1.6); ax.set_aspect("equal"); ax.set_xticks([-1, 0, 1]); ax.set_yticks([-1, 0, 1])
    ax.set_title(f"{n}, Es/N0 {es} dB\nd_min = {d:.2f}", fontsize=7.5); print(n, round(d, 3))
save(fig, "ch09_constellations")
