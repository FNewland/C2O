"""ch17_ber_fer: uncoded BPSK hard decisions; BER and FER for 128- and 2128-bit frames."""
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
es = np.linspace(-2, 12, 500); p = norm.sf(np.sqrt(2 * 10 ** (es / 10)))
fer = lambda n, x: 1 - (1 - norm.sf(np.sqrt(2 * 10 ** (x / 10)))) ** n
for n in (128, 2128):
    x = brentq(lambda x: fer(n, x) - 0.5, 0, 12); print(n, "FER 0.5 at %.2f dB, BER %.2g" % (x, norm.sf(np.sqrt(2 * 10 ** (x / 10)))))
fig, ax = plt.subplots(figsize=(W, 2.5))
ax.semilogy(es, p, color=GREY, label="bit error rate p = Q(√(2Es/N0))")
ax.semilogy(es, fer(128, es), color=TEAL, label="frame error rate, 128-bit frame")
ax.semilogy(es, fer(2128, es), color=MAG, label="frame error rate, 2128-bit frame")
ax.axhline(0.5, color=INK, ls=":", lw=0.7)
ax.set_ylim(1e-6, 2); ax.set_xlim(-2, 12)
ax.set_xlabel("Es/N0 (dB), uncoded BPSK, hard decisions"); ax.set_ylabel("error rate")
ax.legend(loc="lower left", labelspacing=0.2)
save(fig, "ch17_ber_fer")
