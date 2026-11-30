"""Illustrative T_A model of the caption: galactic 39 K, 0.04 dB zenith atmospheric loss (T_m 275 K, airmass 1/sin),
ground 290 K below the horizon, Gaussian main beam holding 90 % of the power, 10 % in side/back lobes that see what an
omni sees (half sky, half ground). The rev 3 script is not available; this reconstruction reproduces the caption's
numbers (printed)."""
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
def tsky(a):
    am = 1/np.sin(np.radians(np.clip(a, 0.5, 90))); t = 10**(-0.004*am)
    return 39*t + 275*(1 - t)
# direction grid (elevation a, azimuth z), solid-angle weights
A = np.radians(np.linspace(-89.75, 89.75, 360)); Z = np.radians(np.linspace(-179.5, 179.5, 360))
AA, ZZ = np.meshgrid(A, Z, indexing="ij"); dOm = np.cos(AA)
Tb = np.where(AA > 0, tsky(np.degrees(AA)), 290.0)
omni = 0.5*np.sum(tsky(np.degrees(A[A > 0]))[:, None]*np.cos(AA[A > 0]))/np.sum(np.cos(AA[A > 0])) + 0.5*290
def tant(el, bw):
    e = np.radians(el); c = np.sin(AA)*np.sin(e) + np.cos(AA)*np.cos(e)*np.cos(ZZ); th = np.degrees(np.arccos(np.clip(c, -1, 1)))
    B = np.exp(-4*np.log(2)*(th/bw)**2)*dOm
    return 0.9*np.sum(B*Tb)/np.sum(B) + 0.1*omni
els = np.linspace(1, 90, 90)
fig, ax = plt.subplots(figsize=(W, 3.1))
for bw, c, ls in ((45, TEAL, "-"), (25, ORANGE, "-."), (8, MAG, (0, (1, 1)))):   # four series: style + colour (greyscale-safe)
    T = [tant(x, bw) for x in els]; ax.plot(els, T, color=c, ls=ls, label=f"tracked antenna, {bw}° beam")
    if bw == 45: print("45 deg: zenith %.0f K, 10 deg %.0f K" % (tant(90, 45), tant(10, 45)))
ax.axhline(omni, color=BLUE, ls="--", label=f"fixed hemispherical omni ≈ {omni:.0f} K (does not move)"); print("omni", omni)
ax.set_ylim(0, 200); ax.set_xlim(0, 90); ax.set_xlabel("pointing elevation (°)"); ax.set_ylabel("antenna temperature T_A (K)")
ax.set_title("T_A at 437 MHz, quiet rural site (illustrative)"); fig.legend(*ax.get_legend_handles_labels(), loc="outside lower center", ncol=1, fontsize=7.5, labelspacing=0.3, handlelength=2.4)   # below the axes: in the panel it covered the 45° curve
save(fig, "ch07_tant_elev")
