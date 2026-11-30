"""Envelope statistics and spectral regrowth through a saturating amplifier (simulated). The amplifier is a
Rapp model with smoothness p = 2 and output saturation 1, driven so that the rms input equals the saturation level.
The rev 3 amplifier model is not documented; the shapes, not the exact regrowth levels, are the message."""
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
rng = np.random.default_rng(8); nb = 40000; sps = 16; bits = rng.integers(0, 2, nb)
h = rrc(0.35, 2*sps, 10)
I = 2*bits[0::2]-1; Qd = 2*bits[1::2]-1
def shape(a, delay=0):
    up = np.zeros(len(a)*2*sps); up[::2*sps] = a; y = np.convolve(up, h); return np.roll(y, delay)
qpsk = (shape(I) + 1j*shape(Qd))/np.sqrt(2); oqpsk = (shape(I) + 1j*shape(Qd, sps))/np.sqrt(2)
gmsk = cpm(bits, 0.5, sps, 0.3)
sl = slice(40*sps, -40*sps)
sigs = [("QPSK, RRC 0.35", qpsk[sl], INK), ("OQPSK, RRC 0.35", oqpsk[sl], ORANGE), ("GMSK BT 0.3", gmsk[sl], MAG)]
def pa(x, p=2.0):
    x = x/np.sqrt(np.mean(abs(x)**2)); a = abs(x); return x/(1 + a**(2*p))**(1/(2*p))
fig, axs = plt.subplots(1, 2, figsize=(W, 2.85))
for n, x, c in sigs:
    a = abs(x)/np.sqrt(np.mean(abs(x)**2)); pk = 20*np.log10(np.quantile(a, 0.999))
    hst, e = np.histogram(a, bins=220, range=(0, 2.2), density=True)
    axs[0].plot(0.5*(e[1:]+e[:-1]), np.minimum(hst, 5.9), color=c, lw=1.0, label=f"{n.split(',')[0]} (99.9 % peak {pk:.1f} dB)"); print(n, round(pk, 2))
    for y, ls, lw in ((x, ":", 0.7), (pa(x), "-", 0.9)):
        f, P = welch(y, fs=sps, nperseg=4096, return_onesided=False, detrend=False); o = np.argsort(f)
        axs[1].plot(f[o], 10*np.log10(P[o]/P.max()), color=c, ls=ls, lw=lw, label=n.split(",")[0] if ls == "-" else None)
axs[0].set_xlim(0, 2.2); axs[0].set_ylim(0, 6); axs[0].set_xlabel("envelope |x| (× rms)"); axs[0].set_ylabel("probability density")
axs[0].set_title("Envelope variation")
axs[1].set_xlim(-2, 2); axs[1].set_ylim(-60, 3); axs[1].set_xlabel("frequency (× Rb)"); axs[1].set_ylabel("PSD (dB)")
axs[1].set_title("PA output (dotted: input)")
fig.legend(*axs[0].get_legend_handles_labels(), loc="outside lower center", ncol=1, fontsize=7, handlelength=1.4, labelspacing=0.2)
save(fig, "ch09_envelope_pa")
