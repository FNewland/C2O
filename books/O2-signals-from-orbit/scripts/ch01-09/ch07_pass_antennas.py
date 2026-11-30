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
from ch07_common import *; from ch06_common import slant, fspl
setup()
el = np.linspace(2, 90, 400); dL = fspl(slant(el), 437.25e6) - fspl(600.0, 437.25e6)
fig, ax = plt.subplots(figsize=(W, 2.7))
# five series: line style varies as well as colour (greyscale-safe)
for g, lab, c, ls in ((g_monopole(el), "vertical monopole (2 dBi peak)", MAG, "-"), (g_turnstile(el), "turnstile / eggbeater (5 dBic peak)", TEAL, (0, (4, 1.5))),
                  (g_qfh(el), "QFH (2 dBic peak)", BLUE, (0, (1, 1))), (g_linden(el), "Lindenblad (2 dBic peak)", GREEN, "-."), (11 + 0*el, "tracked Yagi (12 dBi, 1 dB pointing loss)", ORANGE, (0, (8, 1.5, 1, 1.5)))):
    ax.plot(el, g - dL, color=c, ls=ls, label=lab)
t = g_turnstile(np.array([90.0, 10.0])) - (fspl(slant(np.array([90.0, 10.0])), 437.25e6) - fspl(600.0, 437.25e6)); print("turnstile zenith-10deg loss", t[0]-t[1])
ax.set_ylim(-25, 15); ax.set_xlim(0, 90); ax.set_xlabel("satellite elevation (°)"); ax.set_ylabel("power re. 0 dBi at zenith (dB)")
ax.set_title("Gain towards the satellite minus path loss")
fig.legend(*ax.get_legend_handles_labels(), loc="outside lower center", ncol=2, columnspacing=0.8, handlelength=2.2, fontsize=7)
save(fig, "ch07_pass_antennas")
