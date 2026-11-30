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
from ch06_common import *
setup()
fig, axs = plt.subplots(1, 2, figsize=(W, 2.35))
fr = [(145.935e6, "145.935 MHz", BLUE, (0, (1, 1))), (437.25e6, "437.25 MHz", TEAL, "-"), (2200e6, "2200 MHz", ORANGE, (0, (4, 1.5))), (8400e6, "8400 MHz", MAG, "-.")]
# four series: line style varies as well as colour (greyscale-safe)
d = np.logspace(2, np.log10(40000), 300); ax = axs[0]
for f, lab, col, ls in fr: ax.semilogx(d, fspl(d, f), color=col, ls=ls, label=lab)
for dv, lab in ((600, "LEO\nzenith"), (2831, "LEO\nhorizon"), (35786, "GEO")):
    ax.axvline(dv, color=INK, lw=0.5, ls=":")
    if lab == "GEO": ax.text(dv*0.9, 112, lab, fontsize=7, ha="right", va="bottom")   # below the curves: clear of the 8400 MHz line
    else: ax.text(dv*0.9, 207, lab, fontsize=7, ha="right", va="top")
ax.set_xlabel("distance (km)"); ax.set_ylabel("free-space path loss (dB)"); ax.set_ylim(110, 210)
ax.set_title("FSPL = 20·log10(4πd/λ)")
ax = axs[1]; el = np.linspace(0, 90, 181)
for f, lab, col, ls in fr[:3]: ax.plot(el, fspl(slant(el), f), color=col, ls=ls, label=lab)
ax.set_xlabel("elevation (°), 600 km orbit"); ax.set_ylabel("free-space path loss (dB)"); ax.set_xticks([0, 30, 60, 90])
ax.set_title("Across a pass"); ax.set_ylim(128, 172)
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, loc="outside lower center", ncol=4, columnspacing=0.8, handlelength=2.4)
save(fig, "ch06_fspl")
