"""ch14_ber_binary: theory BER of the binary modulations in the ch14 table."""
import numpy as np
from scipy.stats import norm
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
Q = norm.sf
eb = np.linspace(-2, 16, 800); g = 10 ** (eb / 10)
p = Q(np.sqrt(2 * g))
curves = [("BPSK, QPSK per bit, MSK", p, INK, "-"),
          ("GMSK BT 0.3, optimum", Q(np.sqrt(1.787 * g)), MAG, ":"),
          ("diff.-encoded BPSK", 2 * p * (1 - p), GREY, "-."),
          ("DBPSK", 0.5 * np.exp(-g), TEAL, "--"),
          ("coherent BFSK", Q(np.sqrt(g)), ORANGE, "-"),
          ("non-coherent BFSK", 0.5 * np.exp(-g / 2), ORANGE, "--")]
fig, ax = plt.subplots(figsize=(W, 2.85))
for lab, y, c, ls in curves:
    ax.semilogy(eb, y, color=c, ls=ls, label=lab, lw=1.3 if ls == ":" else 1.15)
ax.set_ylim(1e-6, 0.5); ax.set_xlim(-2, 15)
ax.set_xlabel("Eb/N0 (dB)"); ax.set_ylabel("bit error rate")
ax.legend(loc="lower left", fontsize=7.5, labelspacing=0.15, handlelength=2.0, borderaxespad=0.2)
# check the table thresholds
from scipy.optimize import brentq
for lab, f in [("BPSK", lambda x: Q(np.sqrt(2 * x))), ("GMSK", lambda x: Q(np.sqrt(1.787 * x))),
               ("DE-BPSK", lambda x: 2 * Q(np.sqrt(2 * x)) * (1 - Q(np.sqrt(2 * x)))), ("DBPSK", lambda x: .5 * np.exp(-x)),
               ("cohBFSK", lambda x: Q(np.sqrt(x))), ("ncBFSK", lambda x: .5 * np.exp(-x / 2))]:
    print(lab, [round(10 * np.log10(brentq(lambda x: f(x) - t, 0.01, 100)), 2) for t in (1e-3, 1e-5)])
save(fig, "ch14_ber_binary")
