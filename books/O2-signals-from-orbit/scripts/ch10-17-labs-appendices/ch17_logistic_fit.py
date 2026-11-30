"""ch17_logistic_fit: Worked example 17.1 with the counts printed in the text (1,5,9,18,19,22,25 of 30);
ML logistic fit, parametric bootstrap (2000 resamples, seed 16), Wilson intervals, exact (1-p)^128."""
import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
x = np.arange(3.5, 6.51, 0.5); k = np.array([1, 5, 9, 18, 19, 22, 25]); n = 30
def fit(k):
    def nll(t):
        x50, ls = t; P = 1 / (1 + np.exp(-(x - x50) / np.exp(ls))); P = np.clip(P, 1e-12, 1 - 1e-12)
        return -np.sum(k * np.log(P) + (n - k) * np.log(1 - P))
    r = minimize(nll, [5.0, np.log(0.7)], method="Nelder-Mead", options=dict(xatol=1e-6, fatol=1e-9))
    return r.x[0], np.exp(r.x[1])
x50, s = fit(k); print("x50 %.2f s %.2f x90 %.2f" % (x50, s, x50 + np.log(9) * s))
rng = np.random.default_rng(16); bs = np.array([fit(rng.binomial(n, k / n))[0] for _ in range(2000)])
lo, hi = np.percentile(bs, [2.5, 97.5]); print("bootstrap 95 %% CI [%.2f, %.2f]" % (lo, hi))
z = 1.96; ph = k / n; den = 1 + z * z / n; cen = (ph + z * z / (2 * n)) / den
hw = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
xx = np.linspace(3, 7.5, 300)
exact = (1 - norm.sf(np.sqrt(2 * 10 ** (xx / 10)))) ** 128
fig, ax = plt.subplots(figsize=(W, 2.7))
ax.axvspan(lo, hi, color=TEAL, alpha=0.15, lw=0, label="bootstrap 95 % CI")
ax.plot(xx, exact, color=GREY, ls="--", lw=1.1, label="exact curve")
ax.plot(xx, 1 / (1 + np.exp(-(xx - x50) / s)), color=TEAL, label="logistic fit")
ax.axvline(5.12, color=ORANGE, lw=1.0, label="true 50 % point")
ax.axhline(0.5, color=INK, ls=":", lw=0.7)
ax.errorbar(x, ph, yerr=[ph - (cen - hw), (cen + hw) - ph], fmt="o", color=MAG, ms=3.5, capsize=1.8, elinewidth=0.9,
            label="frames OK / 30")
ax.set_xlabel("Es/N0 (dB)"); ax.set_ylabel("fraction of frames recovered"); ax.set_ylim(-0.03, 1.05); ax.set_xlim(3, 7.5)
ax.legend(loc="upper left", fontsize=7.5, labelspacing=0.15, handlelength=1.5)
save(fig, "ch17_logistic_fit")
