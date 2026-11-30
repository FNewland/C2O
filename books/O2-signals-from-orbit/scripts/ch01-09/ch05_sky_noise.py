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
tab = [("city", 76.8, 27.7, MAG, "o"), ("residential", 72.5, 27.7, ORANGE, "s"), ("rural", 67.2, 27.7, GREEN, "^"),
       ("quiet rural", 53.6, 28.6, BLUE, "D"), ("galactic", 52.0, 23.0, TEAL, "v")]
# five series: solid/dashed already marks the P.372 limit, so each series also gets its own marker (greyscale-safe)
MK = dict(ms=3.4, markevery=(32, 45), mec="white", mew=0.4)
f1 = np.logspace(np.log10(20), np.log10(250), 200); f2 = np.logspace(np.log10(250), np.log10(3000), 200)
Ta = lambda f, c, d: 290*10**((c - d*np.log10(f))/10)
fig, ax = plt.subplots(figsize=(W, 3.1))
for n, c, d, col, mk in tab:
    ax.loglog(f1, Ta(f1, c, d), color=col, label=n, marker=mk, **MK); ax.loglog(f2, Ta(f2, c, d), color=col, ls="--", lw=0.9, marker=mk, **MK)
    print(n, round(Ta(145.9, c, d)), round(Ta(437, c, d), 1))
for fv in (145.9, 437.3, 2200):
    ax.axvline(fv, color=GREY, lw=0.6)
ax.axvline(250, color=INK, lw=0.8, ls="-.")
top = ax.secondary_xaxis("top"); top.set_xticks([145.9, 250, 437.3, 2200], ["145.9", "P.372\nlimit", "437.3", "2200"])
top.tick_params(labelsize=7, length=2); top.minorticks_off()
ax.axhline(290, color=GREY, lw=0.7, ls=":"); ax.text(21, 335, "290 K: ground", fontsize=7)
ax.axhline(2.7, color=INK, lw=0.7, ls=":"); ax.text(21, 3.1, "cosmic background 2.7 K", fontsize=7)
ax.plot([436, 436], [3000, 10000], color=INK, lw=3, solid_capstyle="butt")
ax.text(470, 5500, "measured,\ncity, 436 MHz\n(Estévez)", fontsize=7, va="center")
ax.set_xlim(20, 3000); ax.set_ylim(1, 3e5)
ax.set_xlabel("frequency (MHz)"); ax.set_ylabel("antenna noise temperature (K)")
ax.set_title("External noise (medians, ITU-R P.372 Table 1)")
from matplotlib.lines import Line2D
fig.legend([Line2D([], [], color=t[3], marker=t[4], ms=3.4, mec="white", mew=0.4) for t in tab], [t[0] for t in tab], loc="outside lower center", ncol=5, columnspacing=0.8, handlelength=1.2)
save(fig, "ch05_sky_noise")
