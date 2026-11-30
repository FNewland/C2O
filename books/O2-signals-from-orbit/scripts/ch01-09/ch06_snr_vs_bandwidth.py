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
CN0 = 49.1; B = np.logspace(0, 5.5, 200)
fig, ax = plt.subplots(figsize=(W, 2.35))
ax.semilogx(B, CN0 - 10*np.log10(B), color=TEAL, label="SNR in B = C/N0 − 10·log10(B)")
for b, txt, off, ha in ((1, "C/N0 = 49.1 dB-Hz\n(SNR in 1 Hz)", (6, 2), "left"), (9600, "Es/N0 = 9.3 dB\n(B = Rs = 9600)", (-5, -27), "right"),
                         (1e5, "full-band SNR\n= −0.9 dB\n(B = fs = 100 kHz)", (-2, -36), "center")):
    v = CN0 - 10*np.log10(b); ax.plot(b, v, "o", color=MAG, ms=4)
    ax.annotate(txt, (b, v), xytext=off, textcoords="offset points", fontsize=7.5, ha=ha, va="bottom")
ax.set_xlabel("measurement bandwidth B (Hz)"); ax.set_ylabel("SNR (dB)"); ax.set_ylim(-30, 62)
ax.set_title("One signal, many 'SNRs'"); ax.legend(loc="upper right")
save(fig, "ch06_snr_vs_bandwidth")
