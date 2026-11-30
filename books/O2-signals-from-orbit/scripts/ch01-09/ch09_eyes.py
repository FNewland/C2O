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
from ch09_common import rrc
import numpy as np
setup()
rng = np.random.default_rng(2); sps = 16; h = rrc(0.35, sps, 8); nb = 400
b = 2*rng.integers(0, 2, nb) - 1; up = np.zeros(nb*sps); up[::sps] = b
tx = np.convolve(up, h); rx = np.convolve(tx, h)
sc_tx = 1/np.max(np.abs(np.convolve(np.r_[1], h))); txs = tx*np.sqrt(sps)/np.sqrt(sps)
noise = np.sqrt(0.5*10**(-12/10))*rng.normal(size=len(tx))   # h has unit energy, so Es = 1 and N0/2 = 0.5*10^(-1.2)
rxn = np.convolve(tx + noise, h)
def traces(x, delay):
    out = []
    for k in range(20, 220):
        i0 = delay + k*sps - sps; seg = x[i0:i0 + 2*sps + 1]
        if len(seg) == 2*sps + 1: out.append(seg)
    return np.array(out)
d1 = len(h)//2; d2 = len(h) - 1
A = traces(tx, d1); B = traces(rx, d2); C = traces(rxn, d2)
norm1 = np.max(np.abs(B[:, sps])); A = A/np.max(np.abs(A)); B = B/norm1; C = C/norm1
fig, axs = plt.subplots(1, 3, figsize=(W, 1.95), sharey=True)
tt = np.arange(-sps, sps+1)/sps
for ax, X, ttl in zip(axs, (A, B, C), ("after transmit\nRRC only", "after matched\nreceive RRC", "the same,\nEs/N0 = 12 dB")):
    ax.plot(tt, X.T, color=TEAL, lw=0.4, alpha=0.35); ax.axvline(0, color=MAG, lw=0.8)
    ax.set_title(ttl, fontsize=7.5); ax.set_xlabel("time (symbols)"); ax.set_xticks([-1, 0, 1]); ax.set_ylim(-1.6, 1.6)
axs[0].set_ylabel("amplitude")
save(fig, "ch09_eyes")
