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
fig, axs = plt.subplots(1, 2, figsize=(W, 2.3))
ax = axs[0]; th = np.logspace(np.log10(3), np.log10(130), 200)
ax.semilogx(th, 10*np.log10(41000/th**2), color=TEAL)
for g, lab, off, ha in ((34.4, "3 m dish, S-band", (5, 2), "left"), (12, "Yagi 12 dBi", (5, 3), "left"), (5.5, "eggbeater ~5.5 dBic", (-5, -6), "right")):
    t = np.sqrt(41000/10**(g/10)); ax.plot(t, g, "o", color=MAG, ms=4); print(lab, round(t, 1))
    ax.annotate(lab, (t, g), xytext=off, textcoords="offset points", fontsize=7.5, ha=ha, va="top" if g < 6 else "bottom")
ax.set_xticks([3, 10, 30, 100], ["3", "10", "30", "100"]); ax.set_xlabel("half-power beamwidth θ (°)"); ax.set_ylabel("gain (dBi)")
ax.set_title("G ≈ 41 000 / θ²"); ax.set_ylim(0, 38)
ax = axs[1]; D = np.linspace(0.3, 5, 200)
for f, lab, col in ((437e6, "437 MHz", BLUE), (2.25e9, "2.25 GHz", ORANGE), (8.4e9, "8.4 GHz", MAG)):
    ax.plot(D, 10*np.log10(0.55*(np.pi*D*f/299792458)**2), color=col, label=lab)
ax.set_xlabel("dish diameter D (m)"); ax.set_ylabel("gain (dBi), η = 0.55"); ax.set_title("Dish: G = η(πD/λ)²")
ax.legend(loc="lower right")
print("3 m at 437:", 10*np.log10(0.55*(np.pi*3*437.25e6/299792458)**2))
save(fig, "ch07_gain_beamwidth")
