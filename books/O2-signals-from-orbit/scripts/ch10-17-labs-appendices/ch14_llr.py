"""ch14_llr: BPSK conditional densities at Es/N0 = 3 dB and the LLR line for three SNRs."""
import numpy as np
from scipy.stats import norm
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.35), gridspec_kw=dict(wspace=0.45))
EsN0 = 10 ** 0.3; sig = np.sqrt(1 / (2 * EsN0)); y = np.linspace(-3, 3, 600)
pm, pp = norm.pdf(y, -1, sig), norm.pdf(y, 1, sig)
a.plot(y, pm, color=MAG, label="sent −1 (bit 1)"); a.plot(y, pp, color=TEAL, label="sent +1 (bit 0)")
m = y >= 0; pe = norm.sf(1 / sig)
a.fill_between(y[m], pm[m], color=MAG, alpha=0.25, lw=0, label=f"error area = {pe:.3f}")
a.axvline(0, ymax=0.68, color=INK, ls=":", lw=0.8)
a.set_ylim(0, 1.25); a.set_xlabel("matched-filter sample y"); a.set_ylabel("p(y | symbol)")
a.set_title("BPSK at Es/N0 = 3 dB")
a.legend(loc="upper center", ncol=1, fontsize=7.5, labelspacing=0.15, handlelength=1.4, borderaxespad=0.1)
for dB, c in ((0, GREY), (3, TEAL), (6, MAG)):
    k = 4 * 10 ** (dB / 10); b.plot(y, k * y, color=c, label=f"{dB} dB: LLR = {k:.1f}·y")
b.axhline(0, color=INK, lw=0.7)
b.set_xlabel("matched-filter sample y"); b.set_ylabel("LLR = ln p(y|+1)/p(y|−1)")
b.set_title("The LLR is a line in y")
b.legend(loc="lower right", bbox_to_anchor=(1.05, -0.02), fontsize=7.5, title="Es/N0", title_fontsize=7.5, labelspacing=0.15, handlelength=1.0, handletextpad=0.4, borderaxespad=0.1)
save(fig, "ch14_llr")
