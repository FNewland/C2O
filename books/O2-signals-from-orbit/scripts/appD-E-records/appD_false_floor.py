"""appD_false_floor: non-coherent 4-FSK SER, measured (analysis/ws3/out/s5.json, FSK4, counts[0]/counts[2],
genie tone bank) against the exact alternating sum (analysis/ws3/theory.py:ser_ncmfsk) and the theory as
first written (Rician integral with ln I0(a) -> a - ln(2 pi a)/2 for a >= 30, 1 - Pc; reconstructed here from
the docstring of ser_ncmfsk). 95 % Clopper-Pearson intervals (two-sided)."""
import sys
from _sr1 import *
import numpy as np
from scipy.special import i0e
from scipy.stats import beta
sys.path.insert(0, REPO)
from analysis.ws3 import theory as T
apply_style(); plt.rcParams["axes.axisbelow"] = True

def first(e, M=4, N=200000):
    g = 10 ** (e / 10); s = np.sqrt(2 * g); r = np.linspace(1e-6, s + 40, N); a = s * r
    lnI0 = np.where(a >= 30, a - 0.5 * np.log(2 * np.pi * a), np.log(i0e(a)) + a)
    pdf = r * np.exp(-(r ** 2 + s ** 2) / 2 + lnI0)
    return 1 - np.trapezoid(pdf * (1 - np.exp(-r ** 2 / 2)) ** (M - 1), r)

rows = J("analysis/ws3/out/s5.json")["FSK4"]
x = np.array([q["esn0_db"] for q in rows]); k = np.array([q["counts"][0] for q in rows]); n = np.array([q["counts"][2] for q in rows])
e = np.linspace(-4, 16, 241)
ex = T.ser_ncmfsk(e, 4)
ef = np.linspace(10.5, 16, 56); fw = np.array([first(v) for v in ef])
fig, ax = plt.subplots(figsize=(W, 2.75))
ax.semilogy(ef, fw, "--", color=ORANGE, lw=1.3, label="theory as first written (asymptotic ln I$_0$, 1 − P$_c$)")
ax.semilogy(e, ex, "-", color=TEAL, lw=1.2, label="exact alternating sum")
ok = k > 0
lo = beta.ppf(0.025, k[ok], n[ok] - k[ok] + 1); hi = beta.ppf(0.975, k[ok] + 1, n[ok] - k[ok])
p = k[ok] / n[ok]
lo = np.where(np.isnan(lo), 1e-9, lo)
ax.errorbar(x[ok], p, yerr=[p - np.maximum(lo, 1.01e-6), hi - p], fmt="o", color=MAG, ms=3.2, lw=0.9, capsize=1.5,
            label="measured, genie tone bank (95 % CI)")
z = ~ok
ax.semilogy(x[z], 1 - 0.025 ** (1 / n[z]), "v", color=MAG, mfc="white", ms=4, label="0 errors: 95 % upper limit")
ax.set_ylim(1e-6, 1); ax.set_xlim(-4, 16)
ax.set_xlabel("$E_s/N_0$ per tone (dB)"); ax.set_ylabel("symbol error rate,\nnon-coherent 4-FSK")
ax.legend(loc="lower left", fontsize=7.2, handlelength=1.8)
fig.tight_layout()
save(fig, "appD_false_floor")
i12 = list(x).index(12.0)
print("12 dB measured %.2e exact %.2e first %.2e; 13 dB: %d/%d, exact expects %.1f" % (
    k[i12] / n[i12], T.ser_ncmfsk(12, 4)[0], first(12), k[i12 + 1], n[i12 + 1], T.ser_ncmfsk(13, 4)[0] * n[i12 + 1]))
