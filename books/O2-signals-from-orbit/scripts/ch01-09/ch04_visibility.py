"""ch04_visibility: pass duration (Fig. 4.9). Left: overhead pass vs altitude, masks 0 and 10 deg (eq. 4.x).
Right: 600 km, duration vs maximum elevation. Spherical, non-rotating Earth."""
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
mu, RE = 3.986004418e14, 6371e3
def lam(h, emin): return np.arccos(RE*np.cos(emin)/(RE + h)) - emin
def central(h, el): return np.arccos(RE*np.cos(el)/(RE + h)) - el     # station-satellite central angle at elevation el
h = np.linspace(300e3, 1500e3, 200)
fig, (A, B) = plt.subplots(1, 2, figsize=(W, 2.3))
for emin, ls in [(0, "-"), (10, "--")]:
    w = np.sqrt(mu/(RE + h)**3)
    A.plot(h/1e3, 2*lam(h, np.radians(emin))/w/60, color=TEAL, ls=ls, label=f"mask {emin}°")
A.set_xlabel("altitude (km)"); A.set_ylabel("time above mask (min)"); A.set_title("Overhead pass", fontsize=8); A.legend(loc="upper left")
h6 = 600e3; w6 = np.sqrt(mu/(RE + h6)**3)
emax = np.radians(np.linspace(0.5, 90, 400))
for emin, ls in [(0, "-"), (10, "--")]:
    g = lam(h6, np.radians(emin)); b = central(h6, emax)          # cross-track offset = central angle at max elevation
    with np.errstate(invalid="ignore"):
        half = np.arccos(np.cos(g)/np.cos(b))                     # along-track half-angle on the sphere
    dur = np.where(b < g, 2*half/w6/60, 0)
    B.plot(np.degrees(emax), dur, color=MAG, ls=ls, label=f"mask {emin}°")
B.set_xlabel("max elevation of the pass (deg)"); B.set_ylabel("time above mask (min)"); B.set_title("600 km orbit", fontsize=8)
B.legend(loc="lower right"); B.set_xticks([0, 30, 60, 90])
save(fig, "ch04_visibility")
for hh in (600e3, 400e3):
    w = np.sqrt(mu/(RE + hh)**3); print(hh/1e3, [round(2*lam(hh, np.radians(m))/w/60, 1) for m in (0, 10)])
