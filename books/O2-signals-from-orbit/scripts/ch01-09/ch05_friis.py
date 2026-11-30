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
# Worked example 5.2 (437.25 MHz): cable 7.17 dB, LNA NF 0.9 dB / 20 dB, SDR NF 7 dB
L = 5.22; Tc = 1223; Tl = 67; G = 100; Ts = 1163   # the rounded values used in the text
arr = {"no LNA": (Tc, 0, L*Ts), "LNA at\nreceiver": (Tc, L*Tl, L*Ts/G), "LNA at\nantenna": (Tc/G, Tl, L*Ts/G)}
fig, axs = plt.subplots(1, 2, figsize=(W, 2.3), width_ratios=[1, 1.05])
ax = axs[0]; x = np.arange(3)
for i, (k, (c, l, s)) in enumerate(arr.items()):
    ax.bar(i, c, 0.6, color=GREY, label="cable" if i == 0 else None)
    ax.bar(i, l, 0.6, bottom=c, color=TEAL, label="LNA" if i == 0 else None)
    ax.bar(i, s, 0.6, bottom=c+l, color=MAG, label="SDR" if i == 0 else None)
    T = c+l+s; print(k.replace("\n", " "), round(T), round(10*np.log10(1+T/290), 1))
    lab = ("7293 K\nNF 14.2 dB", "1632 K\nNF 8.2 dB", "140 K\nNF 1.7 dB")[i]  # as in Worked example 5.2
    ax.text(i, T+150, lab, ha="center", va="bottom", fontsize=7.5)
ax.set_xticks(x, list(arr)); ax.set_ylim(0, 11000); ax.set_ylabel("receiver noise temperature (K)")
ax.tick_params(axis="x", length=0); ax.grid(axis="x", visible=False)
h, l_ = ax.get_legend_handles_labels(); ax.legend([h[0], h[2], h[1]], [l_[0], l_[2], l_[1]], loc="upper right", handlelength=1.0)
ax.set_title("Contributions, 437 MHz"); ax.set_xlim(-0.55, 2.55); ax.set_yticks([0, 2000, 4000, 6000, 8000])
ax = axs[1]; Ta = np.linspace(30, 5000, 500)
ax.plot(Ta, 10*np.log10((Ta+1632)/(Ta+140)), color=TEAL)
for t0 in (300, 1000, 3000):
    g = 10*np.log10((t0+1632)/(t0+140)); ax.plot(t0, g, "o", color=MAG, ms=4)
    ax.annotate(f"{g:.1f} dB at {t0} K", (t0, g), xytext=(6, 4) if t0 < 3000 else (2, -13), ha="left" if t0 < 3000 else "right", textcoords="offset points", fontsize=7.5)
ax.set_xlabel("antenna temperature T_ant (K)"); ax.set_ylabel("C/N0 gained (dB)"); ax.set_ylim(0, 10.5)
ax.set_title("LNA moved to the antenna")
save(fig, "ch05_friis")
