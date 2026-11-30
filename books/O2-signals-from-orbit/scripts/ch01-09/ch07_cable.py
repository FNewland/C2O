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
ft = 35/0.3048/100   # 35 m in hundreds of feet
A = lambda F: (0.290501*np.sqrt(F) + 0.000396*F)*ft
F = np.linspace(30, 1000, 400)
fig, ax = plt.subplots(figsize=(W, 2.45))
ax.plot(F, A(F), color=TEAL, label="LMR-240-UF, 35 m (datasheet formula)")
ax.plot([150, 450], [3.0*ft, 5.3*ft], "s", color=ORANGE, ms=4, label="standard LMR-240, 35 m (datasheet points)")
for f, off, ha, nm in ((145.935, (8, -6), "left", "145.9"), (401.025, (-6, 6), "right", "401.0"), (437.25, (6, -14), "left", "437.3")):
    L = A(f); T = (10**(L/10)-1)*290; ax.plot(f, L, "o", color=MAG, ms=4)
    ax.annotate(f"{nm} MHz: {L:.1f} dB\n= {T:.0f} K added", (f, L), xytext=off, textcoords="offset points", fontsize=7.5, ha=ha, va="bottom" if off[1] > 0 else "top")
    print(f, round(L, 2), round(T))
ax.set_xlabel("frequency (MHz)"); ax.set_ylabel("loss in 35 m (dB)"); ax.set_title("A 35 m feedline: loss grows roughly as √f")
ax.legend(loc="upper left"); ax.set_ylim(1, 12.5); ax.set_xlim(0, 1020)
save(fig, "ch07_cable")
