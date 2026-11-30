"""ch15_ambiguity: 180-degree lock ambiguity; plain NRZ-L vs differentially encoded BPSK (400 000 bits per point)."""
import numpy as np
from scipy.stats import norm
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng = np.random.default_rng(15)
fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.2), gridspec_kw=dict(wspace=0.38, width_ratios=[1, 1.35]))
s = 1 - 2 * rng.integers(0, 2, 400); z = s + 0.32 * (rng.normal(size=400) + 1j * rng.normal(size=400))
a.plot(z.real, z.imag, ".", color=TEAL, ms=1.6)
a.annotate("", (1, 0), (-1, 0), arrowprops=dict(arrowstyle="<->", color=MAG, lw=0.9))
a.text(0, 0.95, "lock at 0°\nor 180°?", color=MAG, fontsize=7.5, ha="center", va="bottom")
a.set_xlim(-2, 2); a.set_ylim(-1.3, 1.9); a.set_xticks([]); a.set_yticks([]); a.grid(False)
a.set_title("After a squaring or\nCostas loop: same picture")
eb = np.arange(0, 10, 2); n = 400_000; plain = []; diff = []
for e in eb:
    rng = np.random.default_rng(1500 + int(e))          # one seed per point
    sig = np.sqrt(1 / (2 * 10 ** (e / 10)))
    d = rng.integers(0, 2, n)
    # plain NRZ-L, loop locked 180 degrees out: every symbol is negated
    y = -(1 - 2 * d) + sig * rng.normal(size=n); plain.append(np.mean((y < 0) != (d == 1)))
    enc = np.concatenate([[0], np.cumsum(d) % 2])                     # differential encoding
    y = -(1 - 2 * enc) + sig * rng.normal(size=n + 1); h = (y < 0).astype(int)
    diff.append(np.mean((h[1:] ^ h[:-1]) != d))
x = np.linspace(0, 11, 300); p = norm.sf(np.sqrt(2 * 10 ** (x / 10)))
b.semilogy(x, p, color=INK, lw=1.1, label="right lock: p")
b.semilogy(x, 2 * p * (1 - p), color=TEAL, ls="-.", lw=1.1, label="2p(1−p)")
b.semilogy(eb, diff, "o", color=TEAL, ms=3.5, label="diff. encoded, sim.")
b.semilogy(eb, plain, "s", color=MAG, ms=3.5, label="plain NRZ-L, sim.")
b.set_ylim(1e-6, 3); b.set_xticks([0, 2, 4, 6, 8, 10]); b.set_xlabel("Eb/N0 (dB)"); b.set_ylabel("bit error rate")
b.set_title("Differential coding survives\nthe wrong lock")
b.legend(loc="lower left", fontsize=7.5, labelspacing=0.15, handlelength=1.5, borderaxespad=0.1)
i = list(eb).index(6); p6 = norm.sf(np.sqrt(2 * 10 ** 0.6))
print(f"6 dB: plain {plain[i]:.4f} (1-p = {1-p6:.4f}), diff {diff[i]:.2e} (2p(1-p) = {2*p6*(1-p6):.2e})")
save(fig, "ch15_ambiguity")
