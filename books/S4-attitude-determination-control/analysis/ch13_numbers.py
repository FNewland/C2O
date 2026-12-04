"""Chapter 13 closed-form numbers: Monte Carlo sample sizes (zero-failure and
one-failure order statistics), the SECULAR-path detumble time, and the AOCS
chain timing budget used in Problem 13.5."""
import math
from scipy.stats import binom, beta

print("== zero-failure sample size n = ceil(ln(1-C)/ln(p)) ==")
for p, C in ((0.95, 0.95), (0.99, 0.95), (0.99, 0.99), (0.9973, 0.95)):
    n = math.ceil(math.log(1-C)/math.log(p))
    print(f"content {p}, confidence {C}: n = {n}; check 1 - p^n = {1-p**n:.4f}")
print("== allowing one failure (second-largest as bound): smallest n with P(X<=1) <= 1-C ==")
for p, C in ((0.99, 0.95),):
    n = next(n for n in range(2, 5000) if binom.cdf(1, n, 1-p) <= 1-C)
    print(f"content {p}, confidence {C}, one exceedance allowed: n = {n}")
print("== Clopper-Pearson upper bound on exceedance probability, 0 failures in 299 ==")
print(f"95 % upper bound: {beta.ppf(0.95, 1, 299):.5f}")
print("== SECULAR detumble (closed-form e-fold 150 s in aocs_basic._tick_secular) ==")
t_sec = 150*math.log(14.0/0.5)
print(f"14 -> 0.5 deg/s: {t_sec:.0f} s (full model 3439-4322 s; ratio {3439/t_sec:.1f}-{4322/t_sec:.1f})")
print("== Problem 13.5 timing budget at 2 Hz ==")
f = 80e6
for name, cyc in (("MEKF propagate + ST update", 60e3), ("reference + PD + allocation", 20e3),
                  ("sensor I/O and checks", 40e3), ("mode logic and FDIR", 15e3)):
    print(f"  {name}: {cyc:.0f} cycles = {cyc/f*1e3:.3f} ms")
tot = (60e3+20e3+40e3+15e3)/f
print(f"  total {tot*1e3:.3f} ms per 500 ms cycle = {100*tot/0.5:.2f} % CPU [ASSUMPTION: cycle counts]")
print("== checks quoted in WE13.2 and 13.1.1 ==")
sig = 0.007
print(f"mean magnitude of 3-axis Gaussian error, sigma {sig} deg: {sig*math.sqrt(8/math.pi):.4f} deg")
print(f"FINE omega_n/2pi = {0.080/(2*math.pi):.4f} Hz; 2 Hz control is {2/(0.080/(2*math.pi)):.0f} x that")
print(f"omega_n h at h = 0.5 s: {0.080*0.5:.3f}")
print(f"bias 2.8e-5 deg/s vs 0.5 deg/s guard: ratio {0.5/2.8e-5:.2e}")
print(f"worst exit rate 0.835 vs 0.5: {100*(0.835/0.5-1):.0f} % above")
