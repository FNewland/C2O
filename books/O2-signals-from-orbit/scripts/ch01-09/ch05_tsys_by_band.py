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
tab = [("galactic", 52.0, 23.0), ("rural", 67.2, 27.7), ("residential", 72.5, 27.7), ("city", 76.8, 27.7)]
def trx(cable_db):  # LNA at the antenna (Worked example 5.2 and Exercise 3)
    L = 10**(cable_db/10); return 290*(10**0.09-1) + (L-1)*290/100 + L*290*(10**0.7-1)/100
fig, ax = plt.subplots(figsize=(W, 2.45))
for j, (f, cab, x0) in enumerate(((145.935, 4.10, 0), (437.25, 7.17, 5))):
    Tr = round(trx(cab))  # 101 K and 140 K, as in the caption; print(f, "T_rx", round(Tr))
    for i, (n, c, d) in enumerate(tab):
        Ta = 290*10**((c - d*np.log10(f))/10); x = x0+i
        ax.bar(x, Ta, 0.7, color=TEAL, label="antenna (sky + man-made)" if (i+j) == 0 else None)
        ax.bar(x, Tr, 0.7, bottom=Ta, color=MAG, label="receiver (LNA at antenna)" if (i+j) == 0 else None)
        ax.text(x, Ta+Tr+250, f"{Ta+Tr:.0f}", ha="center", fontsize=7)
        print(n, round(Ta+Tr), f"rx share {100*Tr/(Ta+Tr):.0f} %")
ax.set_xticks([0, 1, 2, 3, 5, 6, 7, 8], [t[0] for t in tab]*2, fontsize=7, rotation=30, ha="right", rotation_mode="anchor")
ax.tick_params(axis="x", length=0, pad=2); ax.grid(axis="x", visible=False)
ax.text(1.5, 16200, "145.9 MHz", ha="center", fontweight="bold")
ax.text(6.5, 16200, "437.3 MHz\n(P.372 extrapolated)", ha="center", va="center", fontweight="bold")
ax.set_ylim(0, 17500); ax.set_ylabel("system noise temperature (K)")
ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.55))
ax.set_title("Who sets T_sys: antenna or receiver")
save(fig, "ch05_tsys_by_band")
