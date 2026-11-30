"""Monte-Carlo tolerance to an uncorrected frequency offset (the rev 3 script is not available; detectors rebuilt):
DBPSK: integrate-and-dump over each bit, decide on Re(z_k z*_{k-1}).  2-FSK h = 1: tones at +-Rb/2, non-coherent
energy detection with correlators at the nominal tones.  GFSK BT 0.5, h 0.5: a 1-bit differential detector
(sign of Im(r[n] r*[n - sps]) at the bit centre) after a low-pass pre-filter of bandwidth Rb.
Eb/N0 values as in rev 3 (9, 12, 14 dB)."""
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
from ch09_common import cpm
import numpy as np
from scipy.signal import firwin, lfilter
setup()
rng = np.random.default_rng(12); sps = 8; nb = 200000
offs = np.array([0, 0.02, 0.05, 0.08, 0.10, 0.15, 0.20, 0.25, 0.30])
def awgn(x, ebn0_db):
    n0 = sps/10**(ebn0_db/10)       # unit-power signal, sps samples per bit -> Eb = sps
    return x + np.sqrt(n0/2)*(rng.normal(size=len(x)) + 1j*rng.normal(size=len(x)))
def rot(x, df): return x*np.exp(2j*np.pi*df*np.arange(len(x))/sps)
def dbpsk(df):
    b = rng.integers(0, 2, nb); d = np.cumprod(np.where(b, -1, 1)); x = np.repeat(d, sps).astype(complex)
    y = awgn(rot(x, df), 9); z = y.reshape(-1, sps).sum(1)
    dec = (np.real(z[1:]*np.conj(z[:-1])) < 0).astype(int); return np.mean(dec != b[1:])
def fsk(df):
    b = rng.integers(0, 2, nb); x = cpm(b, 1.0, sps)[:nb*sps]
    y = awgn(rot(x, df), 12).reshape(-1, sps); n = np.arange(sps)
    # remove the CPM phase continuity: correlate each bit with both tones (non-coherent)
    t1 = np.exp(1j*np.pi*n/sps); t0 = np.exp(-1j*np.pi*n/sps)
    e1 = np.abs(y @ np.conj(t1)); e0 = np.abs(y @ np.conj(t0)); return np.mean((e1 > e0).astype(int) != b)
lp = firwin(41, 1.0/sps*2*0.5*2, window="hamming")
LAG = None
def gfsk(df):
    b = rng.integers(0, 2, nb); x = cpm(b, 0.5, sps, 0.5)
    y = lfilter(lp, 1, awgn(rot(x, df), 14)); D = np.angle(y[sps:]*np.conj(y[:-sps]))
    gd = 20 + 2*sps  # filter delay + gaussian pulse centre
    idx = np.arange(nb - 8)*sps + gd - sps//2 + sps
    idx = idx[idx < len(D)]; dec = (D[idx] > 0).astype(int); bb = b[:len(idx)]
    # align: find the lag that best matches
    global LAG
    if LAG is None: LAG = min(range(-3, 4), key=lambda L: np.mean(dec[5:-5] != np.roll(bb, L)[5:-5]))   # fixed once, at zero offset
    return np.mean(dec[5:-5] != np.roll(bb, LAG)[5:-5])
res = {}
for name, fn in (("DBPSK", dbpsk), ("FSK", fsk), ("GFSK", gfsk)):
    res[name] = [max(fn(o), 0.5/nb) for o in offs]; print(name, ["%.1e" % v for v in res[name]])
fig, ax = plt.subplots(figsize=(W, 2.75))
for k, c, lab in (("DBPSK", TEAL, "DBPSK, differential detection (Eb/N0 9 dB)"), ("FSK", BLUE, "2-FSK h 1, non-coherent (Eb/N0 12 dB)"),
                  ("GFSK", ORANGE, "GFSK BT 0.5, 1-bit differential (Eb/N0 14 dB)")):
    ax.semilogy(offs, res[k], "o-", color=c, ms=3, label=lab)
ax.set_xlabel("uncorrected frequency offset Δf / Rb"); ax.set_ylabel("bit error rate"); ax.set_ylim(5e-5, 1)
top = ax.secondary_xaxis("top", functions=(lambda x: x*9.6, lambda x: x/9.6)); top.set_xlabel("offset in kHz at 9600 bit/s", fontsize=7.5)
ax.set_title("Tolerance to an uncorrected frequency error", pad=4)
fig.legend(*ax.get_legend_handles_labels(), loc="outside lower center", ncol=1, fontsize=7, labelspacing=0.2)
save(fig, "ch09_doppler")
