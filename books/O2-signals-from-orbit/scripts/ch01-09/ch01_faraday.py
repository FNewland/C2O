"""ch01_faraday: one-way Faraday rotation, 108 deg at 1 GHz for TEC 1e18 m^-2 (ITU-R P.531), scaled 1/f^2 (Fig. 1.13)."""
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
f = np.logspace(2, 4, 200)            # MHz
rot = lambda fm: 108*(1000/fm)**2
fig, ax = plt.subplots(figsize=(W, 2.45))
ax.loglog(f, rot(f), color=TEAL)
ax.axhline(90, color=MAG, ls="--", lw=0.9)
ax.text(9800, 115, "90°: a linear wave arrives crossed", color=MAG, fontsize=7.5, ha="right")
for fm, lab in [(145.9, "145.9 MHz"), (437.25, "437 MHz"), (2200, "2.2 GHz"), (8200, "8.2 GHz")]:
    v = rot(fm)
    ax.plot(fm, v, "o", color=ORANGE, ms=4)
    txt = f"{lab}: {v:,.0f}°" if v >= 10 else f"{lab}: {v:.1f}°"
    if fm > 5000: ax.annotate(txt, (fm, v), xytext=(-6, -2), textcoords="offset points", ha="right", va="top", fontsize=7.5)
    else: ax.annotate(txt, (fm, v), xytext=(6, 3), textcoords="offset points", fontsize=7.5)
ax.set_xlim(80, 12500)
ax.set_xlabel("frequency (MHz)"); ax.set_ylabel("one-way rotation (degrees)")
ax.set_title("Faraday rotation, TEC = 10¹⁸ electrons/m²")
save(fig, "ch01_faraday")
print({fm: round(rot(fm), 1) for fm in (145.9, 437.25, 2200, 8200)})
