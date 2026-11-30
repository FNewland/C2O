"""Synthetic recording at 100 kS/s that loses 819-sample buffers at random times (16 drops while 2.00 s of samples are
written). A 1234.5 Hz tone's phase steps by 2*pi*1234.5*819/1e5 mod 2*pi = 0.69 rad at each drop."""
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
rng = np.random.default_rng(4); fs = 1e5; B = 819; ftone = 1234.5
Nrec = 200000; nd = 16
drop_at = np.sort(rng.choice(np.arange(5000, Nrec - 5000, B), nd, replace=False))   # file sample index where a buffer is lost
lost = np.searchsorted(drop_at, np.arange(Nrec), side="right")*B                     # samples lost before each kept sample
true_n = np.arange(Nrec) + lost
phase = 2*np.pi*ftone*true_n/fs - 2*np.pi*ftone*np.arange(Nrec)/fs                   # phase of the tone re. a perfect one
step = (2*np.pi*ftone*B/fs) % (2*np.pi); print("phase step", step, "rad")
real_T = (Nrec + nd*B)/fs; print("real time %.3f s, missing %.1f %% of real time (%.1f %% of file length)" % (real_T, 100*nd*B/(Nrec+nd*B), 100*nd*B/Nrec))
fig, axs = plt.subplots(1, 2, figsize=(W, 2.35))
ax = axs[0]; t = np.arange(Nrec)/fs; m = t <= 1.0
ax.plot(t[m], np.unwrap(np.mod(phase[m], 2*np.pi)), color=TEAL, lw=1.0)
for d in drop_at[drop_at < fs]: ax.axvline(d/fs, color=MAG, lw=0.5, ls=":")
ax.set_xlabel("time in recording (s)"); ax.set_ylabel("tone phase (rad, unwrapped)"); ax.set_title("Phase jumps at each drop")
ax = axs[1]; tr = true_n/fs
ax.plot(tr, t, color=MAG, label="recording with drops"); ax.plot([0, real_T], [0, real_T], color=GREY, ls="--", label="keeps time")
ax.set_xlabel("wall-clock time (s)"); ax.set_ylabel("samples ÷ fs (s)"); ax.set_title("File time falls behind")
ax.set_xlim(0, real_T); ax.set_ylim(0, 2.1); ax.legend(loc="upper left", fontsize=7, handlelength=1.4)
save(fig, "ch08_drops")
