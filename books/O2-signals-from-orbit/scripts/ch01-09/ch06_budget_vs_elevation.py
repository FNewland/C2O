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
fig, ax = plt.subplots(figsize=(W, 2.9))
for T, col, lab in ((440, TEAL, "T_sys 440 K: LNA at antenna, quiet site"), (1932, ORANGE, "T_sys 1932 K: LNA at receiver, quiet site"),
                    (4632, MAG, "T_sys 4632 K: LNA at receiver, city")):
    ax.plot(el, cn0(el, T), color=col, label=lab)
ax.axhline(53.2, color=INK, ls="--", lw=0.8, label="needed at 9600 bit/s for BER 1e-5: non-coherent FSK, 53.2 dB-Hz")
ax.axhline(49.4, color=INK, ls=":", lw=0.8, label="needed at 9600 bit/s for BER 1e-5: coherent BPSK/MSK, 49.4 dB-Hz")
ax.set_xlim(5, 91); ax.set_ylim(32, 66); ax.set_xlabel("elevation (°)"); ax.set_ylabel("predicted C/N0 (dB-Hz)")
ax.set_title("1 W at 437 MHz from 600 km: C/N0 across a pass")
fig.legend(*ax.get_legend_handles_labels(), loc="outside lower center", ncol=1, handlelength=1.4, labelspacing=0.25)
save(fig, "ch06_budget_vs_elevation")
