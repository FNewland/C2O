"""ch04_burst_phase: phase error pi * fdot * T^2 if the Doppler rate is ignored (Fig. 4.16)."""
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
T = np.logspace(-2, 1, 200)
fig, ax = plt.subplots(figsize=(W, 2.5))
for fd, col in [(131.3, MAG), (51.9, INK), (10.0, GREY)]:
    ax.loglog(T, np.pi*fd*T**2, color=col, label=f"ḟ = {fd} Hz/s")
ax.axhline(np.pi/4, color=INK, ls="--", lw=0.8); ax.text(0.0115, 1.05, "π/4 rad", fontsize=7.5)
for x, lab in [(0.087, "87 ms\nburst"), (0.27, "270 ms\nburst"), (4.33, "4.33 s\nFEC block")]:
    ax.axvline(x, color=GREY, ls=":", lw=0.8); ax.text(x*1.08, 2e-3, lab, fontsize=7)
ax.set_ylim(1e-3, 1e4); ax.set_xlabel("burst or block length T (s)"); ax.set_ylabel("phase error π·ḟ·T² (rad)")
ax.set_title("Ignore the Doppler rate and the phase walks away")
ax.legend(loc="upper left")
save(fig, "ch04_burst_phase")
print([round(np.pi*a*b**2, 2) for a, b in [(131.3, 0.087), (131.3, 0.27), (51.9, 4.33)]])
