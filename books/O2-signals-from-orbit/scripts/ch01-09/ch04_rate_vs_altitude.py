"""ch04_rate_vs_altitude: zenith-pass peak Doppler rate per MHz vs altitude (Fig. 4.15): circular orbit with the
curvature factor, v^2 R_E/(c h (R_E+h)), and the straight-line approximation v^2/(c h); measured per-MHz rates of the
three passes from the table in section 4.9 (-0.3553, -0.3274, -0.2643 Hz/s per MHz)."""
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
mu, RE, c = 3.986004418e14, 6371e3, 299792458.0
h = np.linspace(300e3, 1500e3, 300); v2 = mu/(RE + h)
curv = v2*RE/(c*h*(RE + h))*1e6; straight = v2/(c*h)*1e6
fig, ax = plt.subplots(figsize=(W, 2.5))
ax.plot(h/1e3, curv, color=TEAL, label="zenith pass, circular orbit")
ax.plot(h/1e3, straight, "--", color=GREY, lw=1.0, label="straight-line flyby at range h")
for val, lab, col, dy in [(0.3553, "146 MHz BPSK pass: 0.355", INK, 6), (0.3274, "401 MHz GMSK pass: 0.327", MAG, -6), (0.2643, "437 MHz GMSK pass: 0.264", ORANGE, -9)]:
    ax.axhline(val, color=col, ls=":", lw=1.0)
    ax.annotate(lab, (1490, val), xytext=(0, dy), textcoords="offset points", ha="right", va="center", fontsize=7.5, color=col)
ax.set_xlim(280, 1510); ax.set_ylim(0, 0.72)
ax.set_xlabel("orbit altitude (km)"); ax.set_ylabel("peak |ḟ| per MHz (Hz/s/MHz)")
ax.set_title("Only low Earth orbit gives a Doppler rate this large")
ax.legend(loc="upper right", bbox_to_anchor=(1, 1.0))
save(fig, "ch04_rate_vs_altitude")
print("overstatement 300/1200 km:", [round((1 + hh/RE - 1)*100, 1) for hh in (300e3, 1200e3)])
