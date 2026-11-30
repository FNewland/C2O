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
fig, axs = plt.subplots(1, 2, figsize=(W, 2.3))
t = np.linspace(-5, 5, 2001); f = np.linspace(-1, 1, 1001)
def rc_t(t, b):
    den = 1 - (2*b*t)**2; out = np.sinc(t)*np.where(np.abs(den) < 1e-8, np.pi/4, np.cos(np.pi*b*t)/np.where(np.abs(den) < 1e-8, 1, den)); return out
def rc_f(f, b):
    a = np.abs(f); out = np.zeros_like(f); f1 = (1-b)/2; f2 = (1+b)/2
    out[a <= f1] = 1; m = (a > f1) & (a <= f2)
    if b > 0: out[m] = 0.5*(1 + np.cos(np.pi/b*(a[m] - f1)))
    return out
for b, c in ((0.0, GREY), (0.35, TEAL), (1.0, MAG)):
    axs[0].plot(t, rc_t(t, b), color=c, label=f"β = {b:g}"); axs[1].plot(f, rc_f(f, b), color=c)
k = np.arange(-5, 6); axs[0].plot(k[k != 0], 0*k[k != 0], "o", color=INK, ms=2.5)
axs[0].set_xlabel("time (symbol periods T)"); axs[0].set_ylabel("p(t)"); axs[0].set_title("Zero at all other symbol times")
axs[0].legend(loc="upper right", fontsize=7, handlelength=1.2)
for x in (-0.5, 0.5): axs[1].axvline(x, color=INK, lw=0.5, ls=":")
axs[1].text(0.53, 0.93, "Rs/2", fontsize=7)
axs[1].set_xlabel("frequency (multiples of Rs)"); axs[1].set_ylabel("|P(f)|"); axs[1].set_title("Occupied width (1 + β)·Rs")
save(fig, "ch09_rc_pulses")
