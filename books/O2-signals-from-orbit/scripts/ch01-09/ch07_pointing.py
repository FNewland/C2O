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
e = np.linspace(0, 40, 400)
fig, ax = plt.subplots(figsize=(W, 2.75))
# four series: line style varies as well as colour (greyscale-safe); dotted stays for the -3 dB guide
for bw, c, ls in ((10, MAG, "-"), (25, ORANGE, (0, (4, 1.5))), (45, TEAL, "-."), (70, BLUE, (0, (5, 1.2, 1, 1.2, 1, 1.2)))):
    ax.plot(e, -12*(e/bw)**2, color=c, ls=ls, label=f"beamwidth {bw}° (≈ {10*np.log10(41000/bw**2):.0f} dBi)")
print(12*(10/45)**2, 12*(3/10)**2)
ax.axhline(-3, color=INK, lw=0.6, ls=":", label="−3 dB: error = half the beamwidth")
ax.set_ylim(-12, 0.5); ax.set_xlim(0, 40); ax.set_xlabel("pointing error (°)"); ax.set_ylabel("gain lost (dB)")
ax.set_title("Pointing loss ≈ 12 (θe / θ3dB)² dB")
fig.legend(*ax.get_legend_handles_labels(), loc="outside lower center", ncol=2, fontsize=7, columnspacing=0.8, handlelength=2.4)
save(fig, "ch07_pointing")
