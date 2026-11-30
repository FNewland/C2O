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
fig, axs = plt.subplots(1, 2, figsize=(W, 2.3))
ax = axs[0]; t = np.linspace(0, 1, 2000); x = 0.95*np.sin(2*np.pi*2*t)
def q(x, b):
    L = 2**b; step = 2/L; return np.clip(np.floor(x/step)*step + step/2, -1+step/2, 1-step/2)
ax.plot(t, q(x, 3), color=MAG, lw=1.0, label="3 bits (8 levels)"); ax.plot(t, q(x, 5), color=TEAL, lw=1.0, label="5 bits (32 levels)")
ax.plot(t, x, color=INK, lw=0.6, label="input"); ax.set_xlabel("time (s)"); ax.set_ylim(-1.1, 1.7); ax.set_yticks([-1, 0, 1])
ax.set_title("A sine, coarse ADC"); ax.legend(loc="upper center", fontsize=7, ncol=2, columnspacing=0.6, handlelength=1.2)
ax = axs[1]; N = np.arange(2, 17); rng = np.random.default_rng(0); n = np.arange(200000)
xs = np.sin(2*np.pi*0.0123456*n + 0.3)
sim = [10*np.log10(np.mean(xs**2)/np.mean((q(xs*(1-1e-9), b) - xs)**2)) for b in N]
ax.plot(N, 6.02*N + 1.76, color=TEAL, label="6.02·N + 1.76 dB"); ax.plot(N, sim, "o", color=MAG, ms=3, label="simulated sine")
for b, lab, xy in ((8, "RTL-SDR, HackRF", (8.6, 30)), (12, "Airspy R2", (11.4, 50)), (14, "RSPdx-R2", (13.0, 64))):
    ax.annotate(lab, (b, 6.02*b + 1.76), xytext=xy, fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.6, color=INK))
ax.set_xlabel("ADC bits N"); ax.set_ylabel("SNR of quantisation (dB)"); ax.set_title("Each bit ≈ 6 dB"); ax.legend(loc="upper left", fontsize=7)
save(fig, "ch08_quantisation")
