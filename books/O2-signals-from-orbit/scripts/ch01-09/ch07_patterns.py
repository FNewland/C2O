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
from ch07_common import *
setup()
el = np.linspace(0, 180, 721); th = np.radians(el)
pats = [("monopole:\nnull overhead", g_monopole(el), MAG), ("turnstile,\neggbeater", g_turnstile(el), TEAL),
        ("QFH:\nalmost even", g_qfh(el), BLUE), ("Lindenblad:\nfavours low", g_linden(el), GREEN),
        ("Yagi at 40°:\n12 dBi, 45°", g_yagi(el), ORANGE)]
fig = plt.figure(figsize=(W, 1.32))
gs = fig.add_gridspec(1, 5)
pos = [gs[0, i] for i in range(5)]
for (t, g, c), p in zip(pats, pos):
    ax = fig.add_subplot(p, projection="polar")
    r = np.clip(g, -20, 15) + 20
    ax.plot(th, r, color=c, lw=1.1); ax.fill(th, r, color=c, alpha=0.12)
    ax.set_thetamin(0); ax.set_thetamax(180); ax.set_ylim(0, 35)
    ax.set_yticks([10, 20, 30]); ax.set_yticklabels([]); ax.set_xticks(np.radians([0, 30, 60, 90, 120, 150, 180]))
    ax.set_xticklabels([]); ax.tick_params(pad=0)
    ax.grid(lw=0.4); ax.set_title(t, fontsize=7.5, pad=1)
save(fig, "ch07_patterns")
