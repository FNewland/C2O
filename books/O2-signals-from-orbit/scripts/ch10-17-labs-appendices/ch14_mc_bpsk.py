"""ch14_mc_bpsk: Worked example 14.2 exactly as printed (seed = Eb/N0 in dB), with Clopper-Pearson intervals."""
import numpy as np
from scipy.stats import beta, norm
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
def mc_bpsk(eb_db, max_bits=4_000_000, target=200, block=200_000, seed=0):
    r = np.random.default_rng(seed)
    sigma = np.sqrt(1 / (2 * 10 ** (eb_db / 10)))
    n = k = 0
    while n < max_bits and k < target:
        b = r.integers(0, 2, block)
        y = (1 - 2 * b) + sigma * r.standard_normal(block)
        k += int(np.sum((y < 0) != (b == 1))); n += block
    return k, n
E = np.arange(11); K, N = zip(*[mc_bpsk(e, seed=int(e)) for e in E]); K = np.array(K); N = np.array(N)
p = K / N; lo = beta.ppf(0.025, K, N - K + 1); hi = beta.ppf(0.975, K + 1, N - K)
th = norm.sf(np.sqrt(2 * 10 ** (E / 10)))
for e, k, n, l, h, t in zip(E, K, N, lo, hi, th): print(e, k, n, f"{k/n:.3g} [{l:.3g},{h:.3g}] th {t:.3g}", "MISS" if not l <= t <= h else "")
fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.2), gridspec_kw=dict(wspace=0.42))
x = np.linspace(-0.5, 10.5, 300)
a.semilogy(x, norm.sf(np.sqrt(2 * 10 ** (x / 10))), color=INK, lw=1.0, label="theory")
a.errorbar(E, p, yerr=[p - lo, hi - p], fmt="o", color=TEAL, ms=3, capsize=1.8, elinewidth=0.9, label="Monte Carlo, 95 % CI")
a.set_xlabel("Eb/N0 (dB)"); a.set_ylabel("bit error rate"); a.set_ylim(1e-7, 0.3)
a.set_title("BPSK by Monte Carlo")
a.legend(loc="lower left", labelspacing=0.2, handlelength=1.5, borderaxespad=0.2)
r = p / th
b.errorbar(E, r, yerr=[(p - lo) / th, (hi - p) / th], fmt="o", color=TEAL, ms=3, capsize=1.8, elinewidth=0.9)
b.axhline(1, color=INK, lw=0.9)
b.set_xlabel("Eb/N0 (dB)"); b.set_ylabel("measured / theory")
b.set_title("Measured ÷ theory")
for ax in (a, b): ax.set_xticks([0, 2, 4, 6, 8, 10])
save(fig, "ch14_mc_bpsk")
