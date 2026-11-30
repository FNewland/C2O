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
el = np.linspace(5, 90, 500)
fig, ax = plt.subplots(figsize=(W, 2.45))
ax.axhspan(-25, 0, color=MAG, alpha=0.05, lw=0)
for R, col in ((1200, BLUE), (9600, TEAL), (38400, MAG)):
    ax.plot(el, cn0(el, 1932) - 10*np.log10(R) - 13.4, color=col, label=f"{R} bit/s")
ax.axhline(0, color=INK, lw=0.8); ax.axhline(3, color=GREY, ls=":", lw=0.8)
ax.text(32, 2.6, "a 3 dB design margin", fontsize=7, va="top"); ax.text(89, -1.0, "link does not close", fontsize=7.5, color=MAG, ha="right", va="top")
ax.set_xlim(5, 90); ax.set_ylim(-20, 15); ax.set_xlabel("elevation (°)"); ax.set_ylabel("margin over Eb/N0 = 13.4 dB (dB)")
ax.set_title("Three data rates: 10·log10(8) = 9 dB apart"); ax.legend(loc="lower right")
save(fig, "ch06_margin_rates")
