"""ch14_combining: port of tools/figs_rev3/rev3_figs.py part 1 to the 4.43 in page (content unchanged)."""
import numpy as np, math
from scipy.special import comb
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
def ber_nc_bfsk_L(gb_lin, L):
    # square-law (non-coherent) combining of L equal-SNR diversity branches, binary orthogonal FSK
    g = L * gb_lin; s = 0.0
    for n in range(L):
        cn = sum(comb(2 * L - 1, k) for k in range(L - n)) / math.factorial(n)
        s += cn * (g / 2) ** n
    return math.exp(-g / 2) * s / 2 ** (2 * L - 1)
def req(L, target=1e-3):
    lo, hi = -10.0, 30.0
    for _ in range(80):
        m = (lo + hi) / 2
        if ber_nc_bfsk_L(10 ** (m / 10), L) > target: lo = m
        else: hi = m
    return hi
K = np.arange(1, 17); coh = 10 * np.log10(K)
r1 = req(1); nc = np.array([r1 - req(int(k)) for k in K])
fig, (a, b) = plt.subplots(2, 1, figsize=(W, 3.1), gridspec_kw=dict(hspace=0.95))
a.plot(K, coh, color=TEAL, lw=1.3, label="coherent: 10 log₁₀ K")
a.plot(K, nc, color=ORANGE, lw=1.3, label="non-coherent")
a.text(15.9, 0.5, "CubeBug-2, 8 unequal bursts:\n+7.4 dB over the best burst,\nequal to the MRC ideal (7.4 dB)", fontsize=7.5, color=MAG, ha="right")
a.set_xlabel("identical bursts combined, K"); a.set_ylabel("SNR gain (dB)")
a.set_title("Repeats buy SNR"); a.legend(loc="upper left", labelspacing=0.2, handlelength=1.5)
a.set_xlim(1, 16); a.set_ylim(0, 14)
p = np.logspace(-5, -0.3, 300); n = 640
b.semilogx(p * 100, (1 - p) ** n, color=TEAL, lw=1.3, label="no correction")
pc = [sum(comb(n, j) * q ** j * (1 - q) ** (n - j) for j in range(5)) for q in p]
b.semilogx(p * 100, pc, color=ORANGE, lw=1.3, ls="--", label="up to 4 errors repaired")
for q, lab in ((0.30, "1 burst"), (0.09, "8 bursts"), (0.025, "8 + fusion")):
    b.axvline(q * 100, color=GREY, lw=0.8, ls=":")
    b.text(q * 100 / 1.07, 0.97, lab, fontsize=7.5, color=GREY, rotation=90, ha="right", va="top")
b.set_xlabel("residual bit error rate (%)"); b.set_ylabel("P(frame exact)")
b.set_title("…but frames must be exact")
b.legend(loc="lower left", labelspacing=0.2, handlelength=1.6); b.set_ylim(-0.02, 1.02)
print("nc gain at K=8:", nc[7])
save(fig, "ch14_combining")
