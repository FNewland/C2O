"""ch02_analogue: one message, AM / FM / PM (Fig. 2.3). Smooth illustrative message, 30 Hz carrier."""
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
t = np.linspace(0, 1, 6000)
m = 0.55*np.sin(2*np.pi*1*t + 0.4) + 0.35*np.sin(2*np.pi*2*t + 2.2) + 0.2*np.sin(2*np.pi*3*t + 0.9)
m = m/np.abs(m).max()
fc = 25
am = (1 + 0.5*m)*np.cos(2*np.pi*fc*t)
dt = t[1]-t[0]
fm = np.cos(2*np.pi*fc*t + 2*np.pi*10*np.cumsum(m)*dt)        # peak deviation 10 Hz
pm = np.cos(2*np.pi*fc*t + 1.6*m)                               # peak phase deviation 1.6 rad
fig, axs = plt.subplots(4, 1, figsize=(W, 3.6), sharex=True)
rows = [(m, INK, "message m(t)"), (am, TEAL, "AM: amplitude\nfollows m"), (fm, MAG, "FM: frequency\nfollows m"), (pm, ORANGE, "PM: phase\nfollows m")]
for a, (y, c, lab) in zip(axs, rows):
    a.plot(t, y, color=c, lw=0.9 if y is not m else 1.2)
    a.set_yticks([]); a.grid(axis="y", visible=False)
    a.text(1.03, 0.5, lab, transform=a.transAxes, va="center", ha="left", fontsize=7.5)
axs[1].plot(t, 1 + 0.5*m, "--", color=TEAL, lw=0.8)
axs[-1].set_xlabel("time (s)"); axs[-1].set_xlim(0, 1)
save(fig, "ch02_analogue")
