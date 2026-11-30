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
from scipy.special import erfc
setup()
eb = np.linspace(0, 16, 1601); g = 10**(eb/10)
bpsk = 0.5*erfc(np.sqrt(g)); ncfsk = 0.5*np.exp(-g/2)
fig, axs = plt.subplots(1, 2, figsize=(W, 2.6))
ax = axs[0]
ax.semilogy(eb, bpsk, color=TEAL, label="BPSK, ideal MSK"); ax.semilogy(eb, ncfsk, color=MAG, label="non-coh. FSK")
ax.axhline(1e-5, color=GREY, lw=0.6, ls=":")
for b, col in ((bpsk, TEAL), (ncfsk, MAG)):
    x = np.interp(-5, np.log10(b[::-1]), eb[::-1]); ax.plot(x, 1e-5, "o", color=INK, ms=3)
    left = col == TEAL
    ax.annotate(f"{x:.1f} dB", (x, 1e-5), xytext=(-3 if left else 3, 3), textcoords="offset points", fontsize=7.5, ha="right" if left else "left"); print(x)
ax.set_ylim(1e-7, 1); ax.set_xlim(0, 16); ax.set_xlabel("Eb/N0 (dB)"); ax.set_ylabel("bit error rate")
ax.set_yticks([1e-7, 1e-5, 1e-3, 1e-1]); ax.set_title("BER (derived in Ch. 14)")
ax = axs[1]
for b, col in ((bpsk, TEAL), (ncfsk, MAG)):
    ax.plot(eb, (1-b)**2128, color=col)
ax.set_xlim(0, 16); ax.set_ylim(-0.03, 1.05); ax.set_xlabel("Eb/N0 (dB)"); ax.set_ylabel("P(2128-bit frame error-free)")
ax.set_title("No FEC: frame survival")
# one shared legend below both panels (with Montserrat the in-panel legends covered the curves)
h_, _ = axs[0].get_legend_handles_labels()
fig.legend(h_, ["coherent BPSK, ideal MSK", "non-coherent FSK"], loc="outside lower center", ncol=2, columnspacing=1.5)
print("frame 1e-5,5e-5,1e-4:", [(1-p)**2128 for p in (1e-5, 5e-5, 1e-4)])
save(fig, "ch06_ber_given")
