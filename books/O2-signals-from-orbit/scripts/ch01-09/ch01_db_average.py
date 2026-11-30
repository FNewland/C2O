"""ch01_db_average: never average in dB. 400 exponential power readings, true mean 0 dB, seed 1
(np.random.default_rng(1).exponential(1, 400) reproduces the caption's -2.59 dB / -0.10 dB) (Fig. 1.15)."""
import numpy as np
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
setup()
p = np.random.default_rng(1).exponential(1.0, 400)
pdb = 10*np.log10(p)
m_db, db_m = pdb.mean(), 10*np.log10(p.mean())
print(f"mean of dB {m_db:.2f}, dB of mean {db_m:.2f}")
fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.5), gridspec_kw={"width_ratios": [1.85, 1.25]})
a.plot(np.arange(400), pdb, ".", color=GREY, ms=2.2, label="400 readings (dB)")
a.axhline(db_m, color=TEAL, lw=1.3, label=f"dB of the mean power: {db_m:.2f} dB".replace("-", "−"))
a.axhline(m_db, color=MAG, lw=1.3, ls="--", label=f"mean of the dB values: {m_db:.2f} dB".replace("-", "−"))
a.set_ylim(-42, 10); a.set_yticks(range(-40, 11, 10)); a.set_xlabel("reading number"); a.set_ylabel("power (dB re true mean)")
a.set_title("A fading signal")
a.legend(loc="lower left", fontsize=7, handlelength=1.3, borderaxespad=0.2)
vals = [0, 10, 5, 10*np.log10((1 + 10)/2)]
b.bar([0, 1, 2.35, 3.55], vals, color=[GREY, GREY, MAG, TEAL], width=0.8)
for x, v in zip([0, 1, 2.35, 3.55], vals): b.text(x, v + 0.25, f"{v:.1f}", ha="center", fontsize=7.5)
b.set_xticks([0, 1, 2.35, 3.55]); b.set_xticklabels(["A", "B", "mean\nof dB", "dB of\nmean"], fontsize=7)
b.set_ylim(0, 12); b.set_ylabel("dB"); b.set_title("0 dB and 10 dB"); b.grid(axis="x", visible=False)
save(fig, "ch01_db_average")
