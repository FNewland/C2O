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
from ch09_common import *
setup()
e = np.linspace(-2, 16, 721); g = 10**(e/10)
fig, ax = plt.subplots(figsize=(W, 2.9))
for y, c, ls, lab in ((Q(np.sqrt(2*g)), INK, "-", "coherent BPSK; QPSK and MSK per bit: Q(√(2Eb/N0))"),
                      (Q(np.sqrt(1.787*g)), MAG, ":", "coherent GMSK BT 0.3 (best receiver): Q(√(1.787 Eb/N0))"),
                      (0.5*np.exp(-g), TEAL, "--", "DBPSK, differential detection: ½e^(−Eb/N0)"),
                      (Q(np.sqrt(g)), ORANGE, "-", "coherent orthogonal 2-FSK: Q(√(Eb/N0))"),
                      (0.5*np.exp(-g/2), BLUE, "-.", "non-coherent orthogonal 2-FSK: ½e^(−Eb/2N0)")):   # dash-dot: not the same style as the dashed DBPSK curve (greyscale)
    ax.semilogy(e, y, color=c, ls=ls, label=lab)
ax.set_ylim(1e-6, 0.5); ax.set_xlim(-2, 16); ax.set_xlabel("Eb/N0 (dB)"); ax.set_ylabel("bit error rate")
ax.set_title("Binary modulations in AWGN (derived in Chapter 14)")
fig.legend(*ax.get_legend_handles_labels(), loc="outside lower center", ncol=1, fontsize=7, handlelength=1.8, labelspacing=0.25)
save(fig, "ch09_ber_given")
