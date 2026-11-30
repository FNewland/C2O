"""ch04_slant_range: slant range and FSPL at 437.25 MHz vs elevation, h = 400/600/800 km, spherical Earth (Fig. 4.8)."""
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
RE = 6371e3; c = 299792458.0; f = 437.25e6
e = np.radians(np.linspace(0, 90, 500))
fig, (A, B) = plt.subplots(1, 2, figsize=(W, 2.3))
for h, col in [(400e3, INK), (600e3, TEAL), (800e3, ORANGE)]:
    d = np.sqrt((RE + h)**2 - (RE*np.cos(e))**2) - RE*np.sin(e)
    A.plot(np.degrees(e), d/1e3, color=col, label=f"h = {h/1e3:.0f} km")
    B.plot(np.degrees(e), 20*np.log10(4*np.pi*d*f/c), color=col)
    print(h/1e3, "horizon d", d[0]/1e3, "ratio", d[0]/h, "dB", 20*np.log10(d[0]/h))
A.set_xlabel("elevation (deg)"); A.set_ylabel("slant range d (km)"); A.legend(loc="upper right"); A.set_title("Slant range", fontsize=8)
B.set_xlabel("elevation (deg)"); B.set_ylabel("FSPL at 437.25 MHz (dB)"); B.set_title("Path loss", fontsize=8)
for ax in (A, B): ax.set_xticks([0, 30, 60, 90])
save(fig, "ch04_slant_range")
