"""ch04_pass_doppler: elevation, Doppler and Doppler rate for passes of a 600 km circular orbit at 437.25 MHz with
maximum elevation 90, 60, 30, 10 deg (Fig. 4.12). Spherical, non-rotating Earth; station offset sideways from the
ground track by the central angle that gives each maximum elevation. Prints the table of section 4.7."""
import numpy as np
from scipy.optimize import brentq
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
mu, RE, c, f = 3.986004418e14, 6371e3, 299792458.0, 437.25e6
h = 600e3; r = RE + h; w = np.sqrt(mu/r**3)
def elev(gam): return np.arctan2(np.cos(gam) - RE/r, np.sin(gam))
fig, axs = plt.subplots(1, 3, figsize=(W, 2.5))
for em, col, ls in [(90, MAG, "-"), (60, TEAL, (0, (4, 1.5))), (30, ORANGE, "-."), (10, INK, (0, (1, 1)))]:   # style + colour: greyscale-safe
    b = 0.0 if em == 90 else brentq(lambda g: elev(g) - np.radians(em), 1e-9, 0.5)
    t = np.linspace(-450, 450, 90001)
    gam = np.arccos(np.cos(b)*np.cos(w*t))
    el = np.degrees(elev(gam)); vis = el >= 0
    d = np.sqrt(RE**2 + r**2 - 2*RE*r*np.cos(gam))
    rdot = np.gradient(d, t); fD = -f*rdot/c; fdd = np.gradient(fD, t)
    tm = t[vis]/60
    axs[0].plot(tm, el[vis], color=col, ls=ls, label=f"max {em}°")
    axs[1].plot(tm, fD[vis]/1e3, color=col, ls=ls); axs[2].plot(tm, fdd[vis], color=col, ls=ls)
    print(f"{em:>2}°: {tm.max()-tm.min():.1f} min, swing ±{fD[vis].max()/1e3:.2f} kHz, peak rate {fdd[vis].min():.1f} Hz/s, closest {d.min()/1e3:.0f} km")
axs[0].set_ylabel("elevation (deg)"); axs[0].set_title("Elevation", fontsize=8); axs[0].set_ylim(0, 95); axs[0].set_yticks([0, 30, 60, 90])
axs[1].set_ylabel("Doppler at 437.25 MHz (kHz)"); axs[1].set_title("Doppler shift", fontsize=8)
axs[2].set_ylabel("Doppler rate (Hz/s)"); axs[2].set_title("Rate", fontsize=8)
for a in axs: a.set_xticks([-5, 0, 5])
axs[1].set_xlabel("minutes from closest approach")
fig.legend(*axs[0].get_legend_handles_labels(), loc="outside lower center", ncol=4, columnspacing=1.2)
save(fig, "ch04_pass_doppler")
