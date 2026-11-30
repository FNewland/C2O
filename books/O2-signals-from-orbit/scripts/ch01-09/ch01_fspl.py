"""ch01_fspl: free-space path loss between isotropic antennas, 400-3000 km, four bands (Fig. 1.4)."""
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
c = 299792458.0
d = np.linspace(400e3, 3000e3, 400)
Re, h = 6371e3, 500e3
hor = np.sqrt((Re + h)**2 - Re**2)            # 2573 km
fig, ax = plt.subplots(figsize=(W, 2.55))
for f, lab, col, ls in [(8.2e9, "8.2 GHz (X)", INK, "-"), (2.2e9, "2.2 GHz (S)", ORANGE, "--"), (437.25e6, "437.25 MHz (UHF)", MAG, "-."), (145.9e6, "145.9 MHz (VHF)", TEAL, (0, (1, 1)))]:
    ax.plot(d/1e3, 20*np.log10(4*np.pi*d*f/c), color=col, ls=ls, label=lab)   # line style as well as colour: reads in greyscale
for x, t, ha, dx in [(500, "overhead,\n500 km orbit", "left", 40), (hor/1e3, "horizon,\n500 km orbit", "right", -40)]:
    ax.axvline(x, color=GREY, ls=":", lw=0.9)
    ax.text(x + dx, 186, t, ha=ha, va="top", fontsize=7, color=GREY)
ax.set_ylim(125, 188); ax.set_xlim(300, 3080)
ax.set_xlabel("distance to the satellite (km)"); ax.set_ylabel("free-space path loss (dB)")
ax.set_title("Free-space path loss between isotropic antennas")
h_, l_ = ax.get_legend_handles_labels()
ax.legend(h_[::-1], l_[::-1], loc="lower right", ncol=2, columnspacing=1.0)
save(fig, "ch01_fspl")
print("horizon km", hor/1e3, "delta dB", 20*np.log10(hor/500e3))
