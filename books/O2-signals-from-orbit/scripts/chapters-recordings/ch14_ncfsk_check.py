"""ch14_ncfsk_check: non-coherent 4-FSK symbol error rate three ways -- the closed-form alternating sum, the
numerical integral over the Rician energy of the correct tone (exact ln I0), and the same integral with the
asymptotic shortcut ln I0(a) ~ a - ln(2 pi a)/2 for a > 30 formed as 1 - P(correct) (a false floor) --
plus a Monte Carlo check (>= 200 errors per point, 95 % Clopper-Pearson intervals, seed 14)."""
import sys
sys.path.insert(0, "scripts/chapters-recordings/sim")
from sfo_data import *
from ncfsk import ps_sum, ps_int
from scipy.stats import beta
import matplotlib.pyplot as plt
apply_style()
M = 4
db = np.arange(0, 16.01, 1.0); g = 10 ** (db / 10)
exact = np.array([ps_sum(x, M) for x in g])
integ = np.array([ps_int(x, M, form="pe") for x in g])
short = np.array([ps_int(x, M, short=True) for x in g])
print("max rel diff sum vs integral %.1e" % np.max(np.abs(integ - exact) / exact))
print("12 dB: exact %.2e shortcut %.2e; 13 dB exact %.2e" % (exact[12], short[12], exact[13]))
rng = np.random.default_rng(14)
mc_db = np.array([4, 6, 8, 10, 11, 12, 13.0]); mc = []
for d in mc_db:
    es = 10 ** (d / 10); err = n = 0
    while err < 200:
        k = 20_000
        r = (rng.standard_normal((k, M)) + 1j * rng.standard_normal((k, M))) * np.sqrt(0.5)
        r[:, 0] += np.sqrt(es) * np.exp(2j * np.pi * rng.random(k))
        err += int(np.sum(np.argmax(np.abs(r) ** 2, axis=1) != 0)); n += k
    lo = beta.ppf(0.025, err, n - err + 1); hi = beta.ppf(0.975, err + 1, n - err)
    mc.append((err / n, lo, hi)); print("MC %.0f dB: %d errors in %d -> %.2e [%.2e, %.2e]" % (d, err, n, err / n, lo, hi))
mc = np.array(mc)
fig, ax = plt.subplots(figsize=(4.43, 2.75))
ax.semilogy(db, exact, color=TEAL, lw=1.4, label="alternating sum (exact)")
ax.semilogy(db, integ, "x", color=INK, ms=4.5, mew=0.9, label="integral, exact ln I₀")
ax.semilogy(db, short, ":", color=MAG, lw=1.4, label="integral, ln I₀ shortcut")
ax.errorbar(mc_db, mc[:, 0], yerr=[mc[:, 0] - mc[:, 1], mc[:, 2] - mc[:, 0]], fmt="o", ms=3.2, color=ORANGE,
            capsize=2, lw=0.9, label="Monte Carlo, 95 %")
ax.set_xlabel("Es/N0 (dB)"); ax.set_ylabel("symbol error rate")
ax.set_ylim(1e-9, 1.5); ax.set_xlim(-0.5, 16.5)
ax.legend(loc="lower left", handlelength=1.6, borderaxespad=0.2)
fig.tight_layout()
save(fig, "ch14_ncfsk_check")
