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
el = np.linspace(3, 90, 500)
fig, ax = plt.subplots(figsize=(W, 3.0))
for v, c, lab in ((cn0(el, 1932), MAG, "A: eggbeater, LNA at SDR (today)"), (cn0(el, 440), TEAL, "B: eggbeater, LNA at antenna"),
                  (cn0(el, 440) - gr(el) + 11, ORANGE, "C: tracked crossed Yagi 12 dBic, LNA at antenna")):
    ax.plot(el, v, color=c, label=lab)
    ok = el[v >= 49.9]; print(lab, ok.min() if ok.size else None, [round(float(np.interp(e, el, v)), 1) for e in (90, 30, 10)])
ax.axhline(49.9, color=INK, ls="--", lw=0.8, label="needed: 9600 bit/s at Eb/N0 = 10.1 dB (49.9 dB-Hz)")
ax.set_xlim(0, 92); ax.set_ylim(35, 72); ax.set_xlabel("elevation (°)"); ax.set_ylabel("C/N0 (dB-Hz)")
ax.set_title("1 W at 437 MHz through three stations (600 km orbit)"); fig.legend(*ax.get_legend_handles_labels(), loc="outside lower center", fontsize=7.5, labelspacing=0.3)   # below the axes: in the panel it covered curve A
save(fig, "ch07_budget_rerun")
