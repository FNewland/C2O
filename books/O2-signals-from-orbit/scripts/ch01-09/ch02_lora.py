"""ch02_lora: LoRa SF7, 125 kHz: six plain up-chirps, then data symbols k = 30, 100, 64 (Fig. 2.14).
Instantaneous frequency of each symbol: -BW/2 + BW*((k/2^SF + t/Ts) mod 1)."""
import numpy as np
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
setup()
SF, BW = 7, 125e3; Ts = 2**SF/BW
syms = [0]*6 + [30, 100, 64]
fig, ax = plt.subplots(figsize=(W, 2.2))
for i, k in enumerate(syms):
    t = np.linspace(0, Ts, 2000, endpoint=False)
    fr = (k/2**SF + t/Ts) % 1
    f = -BW/2 + BW*fr
    br = np.where(np.diff(fr) < 0)[0]
    for seg in np.split(np.arange(len(t)), br + 1):
        ax.plot((i*Ts + t[seg])*1e3, f[seg]/1e3, color=TEAL, lw=1.1)
    ax.text((i + 0.5)*Ts*1e3, 72, "up" if k == 0 else f"k={k}", ha="center", fontsize=7.5)
ax.set_ylim(-70, 82); ax.set_xlim(-0.2, 9.4)
ax.set_xlabel("time (ms)"); ax.set_ylabel("frequency (kHz)")
ax.set_title("LoRa SF7, 125 kHz: six up-chirps, three data symbols")
save(fig, "ch02_lora")
print("Ts ms", Ts*1e3, "symbols/s", 1/Ts)
