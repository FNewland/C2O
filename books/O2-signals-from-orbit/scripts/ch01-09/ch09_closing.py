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
el = np.linspace(5, 90, 400)
# four series: line style varies as well as colour (greyscale-safe); plain dashed stays for the 3 dB margin line
cases = [("BPSK 1200 bit/s, coherent", 1200, 8.8, GREY, "-"), ("GMSK 9600, coherent", 9600, 9.3, MAG, (0, (5, 1.2, 1, 1.2, 1, 1.2))),
         ("GFSK 9600, simple 1-bit differential", 9600, 15.2, ORANGE, (0, (1, 1))), ("GMSK 19200, coherent", 19200, 9.3, BLUE, "-.")]
fig, axs = plt.subplots(1, 2, figsize=(W, 2.75), sharey=True)
for ax, T, ttl in ((axs[0], 1932, "Station A: LNA at SDR"), (axs[1], 440, "Station B: LNA at antenna")):
    for n, R, rq, c, ls in cases:
        m = cn0(el, T) - 10*np.log10(R) - rq - 2; ax.plot(el, m, color=c, ls=ls, label=n)
        ok = el[m >= 3]; print(ttl, n, "3 dB above", round(ok.min(), 1) if ok.size else None)
    ax.axhline(0, color=INK, lw=0.6); ax.axhline(3, color=INK, lw=0.7, ls="--"); ax.set_title(ttl); ax.set_xlabel("elevation (°)")
    ax.set_xlim(5, 90); ax.set_ylim(-20, 30)
axs[0].set_ylabel("margin over BER 5×10⁻⁵ (dB)")
fig.legend(*axs[0].get_legend_handles_labels(), loc="outside lower center", ncol=2, fontsize=7, columnspacing=0.8, handlelength=2.4)
save(fig, "ch09_closing")
