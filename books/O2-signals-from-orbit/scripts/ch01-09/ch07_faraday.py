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
f = np.linspace(100, 500, 400)
fig, ax = plt.subplots(figsize=(W, 2.5))
for NT, c, lab in ((1e17, TEAL, "N_T = 10¹⁷ el/m² (10 TECU, quiet)"), (1e18, MAG, "N_T = 10¹⁸ el/m² (100 TECU, busy)")):
    ax.semilogy(f, np.degrees(2.36e-14*50e-6*NT/(f/1000)**2), color=c, label=lab)
for NT in (1e17, 1e18):
    print([round(float(np.degrees(2.36e-14*50e-6*NT/(x/1000)**2))) for x in (437.25, 401.025, 145.935, 2250)])
ax.axhline(360, color=GREY, lw=0.8); ax.text(497, 390, "one full turn", fontsize=7, ha="right", color=INK)
ax.axhline(90, color=GREY, lw=0.8, ls="--"); ax.text(497, 97, "90°: linear–linear null", fontsize=7, ha="right", color=INK)
for fv in (145.9, 401.0, 437.3): ax.axvline(fv, color=INK, lw=0.5, ls=":")
top = ax.secondary_xaxis("top"); top.set_xticks([145.9, 401.0, 437.3], ["145.9", "401.0", "437.3"]); top.tick_params(labelsize=7, length=2)
ax.set_xlim(100, 500); ax.set_xlabel("frequency (MHz)"); ax.set_ylabel("rotation of the polarisation plane (°)")
ax.set_title("Faraday rotation, B = 50 µT", pad=2); ax.legend(loc="upper right", bbox_to_anchor=(1, 0.93))
save(fig, "ch07_faraday")
