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
fig, axs = plt.subplots(1, 2, figsize=(W, 2.15))
f = np.linspace(0, 4, 2000); H2 = 1/(1 + (f/1.0)**4)          # 2nd-order Butterworth, fc = 1 kHz
BN = np.trapezoid(1/(1+(np.linspace(0, 400, 400001))**4), np.linspace(0, 400, 400001))
print("B_N/fc =", BN)
ax = axs[0]
ax.fill_between([0, BN], 0, 1, color=MAG, alpha=0.15, lw=0, label=f"equal-area\nB_N = {BN*1000:.0f} Hz")
ax.plot(f, H2, color=TEAL, label="|H(f)|²,\n3 dB at 1 kHz")
ax.set_xlim(0, 4); ax.set_ylim(0, 1.05); ax.set_xlabel("frequency (kHz)"); ax.set_ylabel("power gain")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, columnspacing=0.6, handlelength=1.0)
ax = axs[1]
nb = np.linspace(-4, 4, 4001); N = 64
def resp(w):
    W_ = np.array([np.sum(w*np.exp(-2j*np.pi*k*np.arange(N)/N)) for k in nb]); return 20*np.log10(np.abs(W_)/np.abs(W_).max()+1e-12)
rect = np.ones(N); hann = np.hanning(N+1)[:N]
for w, c, lab in ((rect, GREY, "rectangular:\nENBW 1.00 bin"), (hann, TEAL, "Hann:\nENBW 1.50 bins")):
    ax.plot(nb, resp(w), color=c, label=lab)
    print(lab, N*np.sum(w**2)/np.sum(w)**2)
ax.set_ylim(-60, 3); ax.set_xlim(-4, 4); ax.set_xticks(range(-4, 5, 2))
ax.set_xlabel("frequency (FFT bins)"); ax.set_ylabel("response (dB)")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, columnspacing=0.6, handlelength=1.0)
save(fig, "ch05_enbw")
