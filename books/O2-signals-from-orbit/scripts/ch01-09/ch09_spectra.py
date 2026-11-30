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
from scipy.signal import welch
setup()
rng = np.random.default_rng(5); nb = 40000; sps = 16; bits = rng.integers(0, 2, nb)
def lin(sym, sps_sym):
    h = rrc(0.35, sps_sym, 10); up = np.zeros(len(sym)*sps_sym, complex); up[::sps_sym] = sym; return np.convolve(up, h)
sig = {}
sig["BPSK, RRC β 0.35"] = (lin(2*bits-1, sps), GREY, "-")
qs = ((2*bits[0::2]-1) + 1j*(2*bits[1::2]-1))/np.sqrt(2)
sig["QPSK, RRC β 0.35"] = (lin(qs, 2*sps), INK, "--")
sig["MSK"] = (cpm(bits, 0.5, sps), ORANGE, "-.")   # six series: line style varies as well as colour (greyscale-safe)
sig["GMSK BT 0.3"] = (cpm(bits, 0.5, sps, 0.3), MAG, "-")
sig["GFSK BT 0.5, h 0.5"] = (cpm(bits, 0.5, sps, 0.5), TEAL, (0, (5, 1.2, 1, 1.2, 1, 1.2)))
sig["2-FSK h 1"] = (cpm(bits, 1.0, sps), BLUE, ":")
fig, ax = plt.subplots(figsize=(W, 2.9))
for k, (x, c, ls) in sig.items():
    f, P = welch(x, fs=sps, nperseg=4096, return_onesided=False, window="hann", detrend=False); o = np.argsort(f); f, P = f[o], P[o]
    ax.plot(f, 10*np.log10(P/P.max()), color=c, ls=ls, lw=0.9, label=k)
    cs = np.cumsum(P)/np.sum(P); bw = f[np.searchsorted(cs, 0.995)] - f[np.searchsorted(cs, 0.005)]; print(k, "99% bw", round(bw, 2))
ax.set_xlim(-2.5, 2.5); ax.set_ylim(-70, 3); ax.set_xlabel("frequency (multiples of the bit rate Rb)"); ax.set_ylabel("PSD (dB re peak)")
ax.set_title("Six waveforms at the same bit rate")
fig.legend(*ax.get_legend_handles_labels(), loc="outside lower center", ncol=3, fontsize=7, columnspacing=0.7, handlelength=2.4)
save(fig, "ch09_spectra")
