"""ch14_ber_mary: M-ary BER per information bit (PSK, square QAM, non-coherent orthogonal M-FSK, exact sum)."""
import numpy as np
from scipy.stats import norm
from scipy.special import comb
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
Q = norm.sf
eb = np.linspace(-4, 22, 1000); g = 10 ** (eb / 10)
def psk(M):
    k = np.log2(M); return 2 * Q(np.sqrt(2 * k * g) * np.sin(np.pi / M)) / k
def qam(M):
    k = np.log2(M); p = 2 * (1 - 1 / np.sqrt(M)) * Q(np.sqrt(3 * k * g / (M - 1))); return (1 - (1 - p) ** 2) / k
def ncfsk(M):
    k = np.log2(M); es = k * g
    ps = sum((-1) ** (n + 1) * comb(M - 1, n) / (n + 1) * np.exp(-n / (n + 1) * es) for n in range(1, M))
    return ps * M / (2 * (M - 1))
curves = [("4-PSK", psk(4), INK, "-"), ("8-PSK", psk(8), TEAL, "-"), ("16-PSK", psk(16), TEAL, "--"),
          ("16-QAM", qam(16), MAG, "-"), ("64-QAM", qam(64), MAG, "--"),
          ("non-coh. 2-FSK", ncfsk(2), ORANGE, "-"), ("non-coh. 4-FSK", ncfsk(4), ORANGE, "--"),
          ("non-coh. 16-FSK", ncfsk(16), ORANGE, ":")]
fig, ax = plt.subplots(figsize=(W, 2.85))
mk = {MAG: "s", ORANGE: "^"}   # >3 series: QAM family squares, FSK family triangles, PSK plain
for i, (lab, y, c, ls) in enumerate(curves):
    ax.semilogy(eb, y, color=c, ls=ls, label=lab, lw=1.35 if ls == ":" else 1.15,
                marker=mk.get(c), ms=3, markevery=(20 * i, 77))
ax.set_ylim(1e-7, 0.5); ax.set_xlim(-4, 21)
ax.set_xlabel("Eb/N0 (dB per information bit)"); ax.set_ylabel("bit error rate")
ax.legend(loc="lower left", ncol=1, fontsize=7.5, labelspacing=0.12, handlelength=1.8, borderaxespad=0.2)
save(fig, "ch14_ber_mary")
