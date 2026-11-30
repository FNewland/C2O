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
from ch09_common import *
setup()
fig, ax = plt.subplots(figsize=(W, 3.15))
eta = np.logspace(np.log10(0.005), np.log10(8), 400); ax.semilogy(10*np.log10((2**eta - 1)/eta), eta, color=INK, lw=1.1, label="Shannon bound: Eb/N0 ≥ (2^η − 1)/η")
ax.axvline(-1.59, color=INK, lw=0.5, ls=":"); ax.text(-1.4, 0.0042, "−1.59 dB", fontsize=7)
pts = []
for M, lab in ((2, "BPSK"), (4, "QPSK"), (8, "8PSK"), (16, "16PSK")): pts.append((req(lambda e: mpsk_pb(M, e)), np.log2(M)/1.35, lab, TEAL))
for M, lab in ((16, "16QAM"), (64, "64QAM")): pts.append((req(lambda e: mqam_pb(M, e)), np.log2(M)/1.35, lab, MAG))
pts.append((req(lambda e: Q(np.sqrt(1.787*10**(e/10)))), 1/0.91, "GMSK BT 0.3", BLUE))
for M in (2, 4, 8, 16, 32): pts.append((req(lambda e: ncfsk_pb(M, e)), np.log2(M)/M, f"{M}FSK", ORANGE))
for sf in (7, 9, 12): pts.append((req(lambda e: ncfsk_pb(2**sf, e)), sf/2**sf, f"LoRa SF{sf}", GREEN))
off = {"BPSK": (-6, 0, "right"), "QPSK": (-6, 0, "right"), "8PSK": (5, -4, "left"), "16PSK": (4, -8, "left"), "16QAM": (5, 3, "left"),
       "64QAM": (5, 3, "left"), "GMSK BT 0.3": (6, -1, "left"), "2FSK": (5, -6, "left"), "4FSK": (5, 2, "left"), "8FSK": (-5, 0, "right"),
       "16FSK": (5, -1, "left"), "32FSK": (5, -2.5, "left")}
MK = {TEAL: "o", MAG: "s", BLUE: "D", ORANGE: "^", GREEN: "v"}   # five groups: marker shape as well as colour (greyscale-safe)
for x, y, lab, c in pts:
    ax.plot(x, y, MK[c], color=c, ms=4.2 if MK[c] in "^v" else 4); dx, dy, ha = off.get(lab, (5, 1, "left"))
    ax.annotate(lab, (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=7, ha=ha, va="center")
    print(lab, round(x, 1), round(y, 3))
ax.text(-1.3, 12.5, "impossible (left of bound)", fontsize=7, color=GREY, va="top")   # one line in headroom above the bound (ylim raised from 8 to 14): the three-line version ran into the curve
ax.text(20.3, 0.5, "bandwidth-\nlimited", fontsize=7, color=GREY); ax.text(15.5, 0.035, "power-limited:\nspend bandwidth,\nsave power", fontsize=7, color=GREY)
ax.set_xlim(-3, 25); ax.set_ylim(0.002, 14); ax.set_xlabel("Eb/N0 needed for BER 10⁻⁵, uncoded (dB)"); ax.set_ylabel("bandwidth efficiency η (bit/s/Hz)")
ax.set_title("Power efficiency against bandwidth efficiency")
from matplotlib.lines import Line2D
h = [Line2D([], [], color=INK)] + [Line2D([], [], color=c, marker=MK[c], ls="", ms=4) for c in (TEAL, MAG, BLUE, ORANGE, GREEN)]
fig.legend(h, ["Shannon bound", "M-PSK, RRC β 0.35", "M-QAM, RRC β 0.35", "GMSK (99 % bandwidth)", "non-coherent M-FSK (M tones)", "LoRa chirps (non-coherent)"],
           loc="outside lower center", ncol=2, fontsize=7, columnspacing=0.8, handlelength=1.4)
save(fig, "ch09_plane")
