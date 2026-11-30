"""ch01_pol_loss: linear-linear mismatch loss -10log10(cos^2 theta), and 3 dB circular vs linear (Fig. 1.11)."""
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
th = np.linspace(0, 89.9, 1000)
L = -10*np.log10(np.cos(np.radians(th))**2)
fig, ax = plt.subplots(figsize=(W, 2.4))
ax.plot(th, L, color=TEAL, label="linear antenna vs linear wave, misaligned by θ")
ax.axhline(3.0103, color=MAG, ls="--", label="circular vs linear: 3 dB at any angle")
for a in (30, 45, 60, 80):
    v = -10*np.log10(np.cos(np.radians(a))**2)
    ax.plot(a, v, "o", color=TEAL, ms=3.5)
    off = {30: (0, 13), 45: (7, -11)}.get(a, (-6, 7))
    ax.annotate(f"{v:.1f} dB", (a, v), xytext=off, textcoords="offset points", ha={30: "center", 45: "left"}.get(a, "right"), fontsize=7.5)
ax.set_xlim(0, 90); ax.set_ylim(0, 30); ax.set_xticks(range(0, 91, 10))
ax.set_xlabel("misalignment angle θ (degrees)"); ax.set_ylabel("mismatch loss (dB)")
ax.set_title("Polarisation mismatch loss")
ax.legend(loc="upper left")
save(fig, "ch01_pol_loss")
