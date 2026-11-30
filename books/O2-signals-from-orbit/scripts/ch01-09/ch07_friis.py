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
L = 5.217; Tc = 1223; Tl = 67; Ts = 1163
rows = [("LNA at the antenna", Tc/100, Tl, L*Ts/100, "140 K (NF 1.7 dB)"),
        ("LNA at the SDR\n(the station today)", Tc, L*Tl, L*Ts/100, "1632 K (NF 8.2 dB)"),
        ("no LNA", Tc, 0, L*Ts, "7293 K (NF 14.2 dB)")]
fig, ax = plt.subplots(figsize=(W, 2.2))
for i, (n, c, l, s, lab) in enumerate(rows):
    ax.barh(i, c, 0.55, color=GREY, label="cable" if i == 0 else None)
    ax.barh(i, l, 0.55, left=c, color=TEAL, label="LNA" if i == 0 else None)
    ax.barh(i, s, 0.55, left=c+l, color=MAG, label="SDR" if i == 0 else None)
    ax.text(c+l+s+120, i, lab, va="center", fontsize=7.5); print(n, round(c+l+s))
ax.set_yticks(range(3), [r[0] for r in rows], fontsize=7.5); ax.tick_params(axis="y", length=0); ax.grid(axis="y", visible=False)
ax.set_xlim(0, 10600); ax.set_xlabel("receiver noise temperature at the antenna terminals (K)")
ax.set_title("Friis cascade at 437 MHz (Worked example 7.3)")
ax.legend(loc="lower right", title="contribution from", title_fontsize=7.5)
save(fig, "ch07_friis")
