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
B = np.logspace(0, 7, 400)
fig, ax = plt.subplots(figsize=(W, 2.5))
for nf, c, lab in ((0, GREY, "ideal receiver (NF 0 dB)"), (1.7, TEAL, "NF 1.7 dB"), (8.2, MAG, "NF 8.2 dB")):
    ax.semilogx(B, -174 + 10*np.log10(B) + nf, color=c, label=lab)
for b, lab in ((1, "1 Hz\n(N0)"), (1.2e3, "1.2 kHz"), (9.6e3, "9.6 kHz"), (1e5, "100 kHz"), (2.4e6, "2.4 MHz")):
    ax.axvline(b, color=INK, lw=0.5, ls=":")
    ax.text(b*1.15, -150 if b == 1 else -168.5, lab, fontsize=7.5, va="bottom", color=INK)
ax.set_xlabel("bandwidth B (Hz)"); ax.set_ylabel("noise power in B (dBm)")
ax.set_title("Thermal noise: −174 dBm/Hz + 10·log10(B) + NF")
ax.set_ylim(-178, -92); ax.legend(loc="upper left")
save(fig, "ch05_noise_vs_bandwidth")
