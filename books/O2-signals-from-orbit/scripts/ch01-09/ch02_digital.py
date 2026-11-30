"""ch02_digital: bits 10110010 as ASK (on-off), FSK, BPSK and QPSK (Fig. 2.6). 3 carrier cycles per bit;
FSK 4 cycles (1) / 2 cycles (0); BPSK 1 -> 0 deg, 0 -> 180 deg; QPSK pairs with the Gray map of Fig. 2.7
(00 45, 01 135, 11 225, 10 315 deg), s = cos(2 pi fc t + phi)."""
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
bits = [1, 0, 1, 1, 0, 0, 1, 0]; sp = 400
t = np.arange(len(bits)*sp)/sp; b = np.repeat(bits, sp)
ask = b*np.cos(2*np.pi*3*t)
ph = 2*np.pi*np.cumsum(np.where(b == 1, 4, 2))/sp
fsk = np.cos(ph - ph[0])
bpsk = np.cos(2*np.pi*3*t + np.pi*(1 - b))
gray = {(0, 0): 45, (0, 1): 135, (1, 1): 225, (1, 0): 315}
qph = np.repeat([np.radians(gray[(bits[i], bits[i+1])]) for i in range(0, 8, 2)], 2*sp)
qpsk = np.cos(2*np.pi*3*t + qph)
fig, axs = plt.subplots(5, 1, figsize=(W, 4.1), sharex=True)
axs[0].step(np.r_[t, 8], np.r_[b, b[-1]], where="post", color=INK, lw=1.2)
for i, v in enumerate(bits): axs[0].text(i + 0.5, 1.2, str(v), ha="center", fontsize=7.5)
axs[0].set_ylim(-0.2, 1.55)
rows = [(ask, TEAL, "ASK\n(on–off)"), (fsk, MAG, "FSK"), (bpsk, ORANGE, "BPSK"), (qpsk, INK, "QPSK:\n2 bits per\nsymbol")]
for a, (y, c, lab) in zip(axs[1:], rows):
    a.plot(t, y, color=c, lw=0.8); a.set_ylim(-1.25, 1.25)
for a, lab in zip(axs, ["bits", "ASK\n(on–off)", "FSK", "BPSK", "QPSK:\n2 bits/symbol"]):
    a.set_yticks([]); a.grid(axis="y", visible=False)
    a.set_xticks(range(9)); a.grid(axis="x", color=LIGHT, lw=0.5)
    a.text(1.02, 0.5, lab, transform=a.transAxes, va="center", ha="left", fontsize=7.5)
for x in (2, 4, 6): axs[4].axvline(x, color=GREY, lw=1.6, alpha=0.6)
axs[-1].set_xlim(0, 8); axs[-1].set_xlabel("time (bit periods)")
save(fig, "ch02_digital")
