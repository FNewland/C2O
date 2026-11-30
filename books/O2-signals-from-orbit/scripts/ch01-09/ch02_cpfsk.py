"""ch02_cpfsk: ten bits 1101000110 as h = 0.5 FSK (Fig. 2.9). Top: instantaneous frequency (x symbol rate) for
rectangular steps (MSK) and Gaussian-smoothed steps (GMSK BT 0.3, zero-padded outside the ten bits).
Bottom: phase. Switched (free-running) oscillators at +-Rs/4: each starts at its own phase; at each switch
the plotted value is the oscillator phase (mod 360) closest to the previous value."""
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
bits = np.array([1, 1, 0, 1, 0, 0, 0, 1, 1, 0]); sp = 200; Nb = len(bits)
t = np.arange(Nb*sp)/sp
nrz = np.repeat(2*bits - 1, sp).astype(float)
f_msk = 0.25*nrz
BT = 0.3; tt = np.arange(-4*sp, 4*sp + 1)/sp
sig = np.sqrt(np.log(2))/(2*np.pi*BT); g = np.exp(-tt**2/(2*sig**2)); g /= g.sum()
pad = np.r_[np.zeros(4*sp), nrz, np.zeros(4*sp)]
f_g = 0.25*np.convolve(pad, g, mode="same")[4*sp:4*sp + Nb*sp]
ph_msk = 360*np.r_[0, np.cumsum(f_msk)[:-1]]/sp
ph_g = 360*np.r_[0, np.cumsum(f_g)[:-1]]/sp
# switched oscillators
osc = {1: lambda x: 90*x, 0: lambda x: -90*x + 75}
ph_sw = np.empty_like(t); prev = 0.0; seg_off = 0.0
for i, bt in enumerate(bits):
    x = t[i*sp:(i+1)*sp]; base = osc[bt](x)
    if i == 0 or bits[i-1] != bt:
        k = np.round((prev - base[0])/360); seg_off = 360*k
    ph_sw[i*sp:(i+1)*sp] = base + seg_off; prev = ph_sw[(i+1)*sp - 1] + (osc[bt](t[(i+1)*sp - 1] + 1/sp) - osc[bt](t[(i+1)*sp - 1]))
fig, (a, b) = plt.subplots(2, 1, figsize=(W, 3.3), sharex=True)
a.plot(np.r_[t, Nb], np.r_[f_msk, f_msk[-1]], color=GREY, label="FSK / MSK (rectangular)")
a.plot(t, f_g, color=MAG, label="GMSK, BT = 0.3 (smoothed)")
for i, v in enumerate(bits): a.text(i + 0.5, 0.33, str(v), ha="center", fontsize=7.5)
a.set_ylim(-0.42, 0.42); a.set_ylabel("frequency\n(× symbol rate)")
a.legend(loc="lower center", bbox_to_anchor=(0.5, -0.03), ncol=2, fontsize=7, columnspacing=1.0)
for i in range(1, Nb):
    if bits[i] != bits[i-1]:
        b.plot([i, i], [ph_sw[i*sp - 1], ph_sw[i*sp]], ":", color=GREY, lw=1.2)
segs = np.split(np.arange(len(t)), [i*sp for i in range(1, Nb) if bits[i] != bits[i-1]])
for k, s in enumerate(segs): b.plot(t[s], ph_sw[s], ":", color=GREY, lw=1.2, label="switched oscillators: phase jumps" if k == 0 else None)
b.plot(t, ph_msk, color=TEAL, label="MSK: continuous, ±90° per bit")
b.plot(t, ph_g, color=MAG, label="GMSK: continuous and smooth")
b.set_ylabel("phase (degrees)"); b.set_xlabel("time (symbol periods)"); b.set_ylim(-130, 940); b.set_yticks([0, 200, 400])
b.legend(loc="upper left", fontsize=7, borderaxespad=0.1)
b.set_xlim(-0.2, 10.2)
save(fig, "ch02_cpfsk")
print("MSK phase at t=2,3,4,7,9,10:", [round(ph_msk[min(int(k*sp), len(t)-1)]) for k in (2, 3, 4, 7, 9)], "GMSK end", round(ph_g[-1]))
