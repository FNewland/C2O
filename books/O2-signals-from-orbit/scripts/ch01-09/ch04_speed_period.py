"""ch04_speed_period: circular-orbit speed and period vs altitude (Fig. 4.2). mu = 3.986e14, R_E = 6371 km."""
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
h = np.logspace(np.log10(200e3), np.log10(40000e3), 400)
a = RE + h; v = np.sqrt(mu/a); T = 2*np.pi*a/v
fig, (A, B) = plt.subplots(1, 2, figsize=(W, 2.2))
for ax in (A, B):
    ax.axvspan(200, 2000, color=GREY, alpha=0.12, lw=0); ax.axvspan(2000, 35786, color=GREY, alpha=0.05, lw=0)
    ax.axvline(35786, color=GREY, ls="--", lw=0.9); ax.set_xscale("log"); ax.set_xlabel("altitude h (km)")
A.plot(h/1e3, v/1e3, color=TEAL); A.set_ylabel("orbital speed (km/s)"); A.set_title("Speed", fontsize=8)
A.text(330, 3.4, "LEO", fontsize=7.5); A.text(4200, 3.4, "MEO", fontsize=7.5); A.text(30000, 7.4, "GEO", fontsize=7.5, ha="right")
B.plot(h/1e3, T/3600, color=MAG); B.set_yscale("log"); B.set_ylabel("period (hours)"); B.set_title("Period", fontsize=8)
B.set_yticks([1.5, 2, 3, 5, 10, 24]); B.set_yticklabels(["1.5", "2", "3", "5", "10", "24"]); B.minorticks_off()
B.axhline(23.934, color=GREY, ls=":", lw=0.8); B.text(250, 26, "one sidereal day", fontsize=7)
h6 = 600e3; T6 = 2*np.pi*(RE + h6)**1.5/np.sqrt(mu)
B.plot(600, T6/3600, "o", color=ORANGE, ms=4)
B.annotate(f"600 km:\n{T6/60:.1f} min", (600, T6/3600), xytext=(0, 26), textcoords="offset points", ha="center", fontsize=7.5,
           arrowprops=dict(arrowstyle="->", lw=0.7, color=INK))
B.set_ylim(1.3, 34)
save(fig, "ch04_speed_period")
print("600 km", T6/60, "min; GEO period h", 2*np.pi*(RE+35786e3)**1.5/np.sqrt(mu)/3600)
