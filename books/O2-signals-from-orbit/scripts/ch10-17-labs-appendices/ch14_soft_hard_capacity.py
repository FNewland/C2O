"""ch14_soft_hard_capacity: capacity of binary antipodal signalling, soft (BI-AWGN, Gauss-Hermite) and hard (BSC)."""
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
gx, gw = np.polynomial.hermite.hermgauss(80)
def c_soft(esn0_db):
    s2 = 1 / (2 * 10 ** (esn0_db / 10)); y = 1 + np.sqrt(2 * s2) * gx      # sent +1
    return 1 - np.sum(gw * np.log2(1 + np.exp(-2 * y / s2))) / np.sqrt(np.pi)
def c_hard(esn0_db):
    p = norm.sf(np.sqrt(2 * 10 ** (esn0_db / 10)))
    return 1 + p * np.log2(p) + (1 - p) * np.log2(1 - p)
es = np.linspace(-10, 8, 400)
cs = np.array([c_soft(e) for e in es]); ch = np.array([c_hard(e) for e in es])
xs = brentq(lambda e: c_soft(e) - 0.5, -6, 2); xh = brentq(lambda e: c_hard(e) - 0.5, -6, 2)
ebs, ebh = xs + 10 * np.log10(2), xh + 10 * np.log10(2)
print(f"rate 1/2: soft Eb/N0 {ebs:.2f} dB, hard {ebh:.2f} dB")
fig, ax = plt.subplots(figsize=(W, 2.3))
ax.plot(es, cs, color=TEAL, label="soft decisions (binary input, Gaussian output)")
ax.plot(es, ch, color=MAG, label="hard decisions (binary symmetric channel)")
ax.axhline(0.5, color=GREY, ls=":", lw=0.8)
ax.plot([xs, xh], [0.5, 0.5], "o", color=INK, ms=3.5)
ax.annotate(f"rate 1/2 needs Eb/N0 ≥ {ebs:.2f} dB (soft)\nor ≥ {ebh:.2f} dB (hard): {ebh - ebs:.1f} dB apart",
            (xh, 0.5), (-9.6, 0.78), fontsize=7.5, arrowprops=dict(arrowstyle="->", lw=0.6, color=INK))
ax.set_xlabel("Es/N0 per binary channel symbol (dB)"); ax.set_ylabel("capacity (bit per symbol)")
ax.set_xlim(-10, 8); ax.set_ylim(0, 1.05)
ax.legend(loc="lower right", labelspacing=0.2)
save(fig, "ch14_soft_hard_capacity")
