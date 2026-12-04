#!/usr/bin/env python3
"""D4 editorial review (2026-12-03): independent recomputation of key results.

Each check reaches a headline number by a route different from the chapter author's script
(Markov/ODE instead of closed form, numerical integration instead of closed form, scipy beta
quantiles instead of bisection, fresh block arithmetic instead of the RBD module, and so on).
Nothing is imported from the chapter scripts. Inputs are typed in from the configs and the
C2O planning table so that a transcription error in a chapter script would show up here.

    python3 analysis/review_independent_checks.py
"""
import math
import numpy as np
from scipy import integrate, stats, linalg

T = 3.0 * 365.25 * 24.0          # h, eps.yaml design_life_years
FIT = 1e-9
rows = []


def check(name, mine, book, tol):
    ok = abs(mine - book) <= tol
    rows.append((name, mine, book, ok))


# 1. H1: mission-success R(3 y) from a fresh block product (C2O FITs, X2 assumptions)
e = lambda fit: math.exp(-fit * FIT * T)
def cold(fit, d=0.1):
    lt = fit * FIT * T
    return math.exp(-lt) * (1 + (1 - math.exp(-d * lt)) / d)
def kofn(k, n, r):
    return sum(math.comb(n, i) * r**i * (1 - r)**(n - i) for i in range(k, n + 1))
wing = 0.99 * e(400)
blocks = [e(10), e(50), e(750), cold(750), e(800), 1 - (1 - wing)**2, e(400), cold(1500),
          cold(2000), 0.98 * e(100), kofn(3, 4, e(1500)), 1 - (1 - e(1500))**2, e(1000),
          e(300), e(1000), e(300), e(100), e(1000)]
R_sys = math.prod(blocks)
check("H1 R(3 y), redundant", R_sys, 0.830295, 5e-7)

# 2. 2-of-2 wings (D4-DR-01): replace the 1-of-2 block with both wings needed
R_22 = R_sys / (1 - (1 - wing)**2) * wing**2
check("Ch3 R(3 y) wings 2-of-2", R_22, 0.7972, 5e-5)

# 3. H2: cold OBC pair by a three-state Markov chain (matrix exponential), not the closed form
lam, d = 1500 * FIT, 0.1
Q = np.array([[-(lam + d * lam), lam, d * lam, 0],    # 0: A on, B dormant ok
              [0, -lam, 0, lam],                      # 1: A failed, B on
              [0, 0, -lam, lam],                      # 2: B failed dormant, A on
              [0, 0, 0, 0]])                          # 3: system failed
p = np.array([1, 0, 0, 0]) @ linalg.expm(Q * T)
check("H2 cold OBC pair d=0.1 (Markov)", 1 - p[3], 0.999167, 5e-7)

# 4. H3: GSFC Weibull first-year survival by integrating the hazard numerically
beta, eta = 0.54, 200.25
H, _ = integrate.quad(lambda t: beta / eta * (t / eta)**(beta - 1), 0, 365.25, limit=200)
check("H3 Weibull R(1 y) via hazard integral", math.exp(-H), 0.251, 5e-4)
# median as the root of R(t) = 0.5 using the numerically integrated hazard (not the closed form)
from scipy.optimize import brentq
med = brentq(lambda t: integrate.quad(lambda u: beta / eta * (u / eta)**(beta - 1), 0, t)[0] - math.log(2), 1, 365)
check("H3 Weibull median (d)", med, 101.6, 0.05)

# 5. H4: Clopper-Pearson interval from scipy beta quantiles (author: bisection)
x, n = 163, 383
lo, hi = stats.beta.ppf(0.025, x, n - x + 1), stats.beta.ppf(0.975, x + 1, n - x)
check("H4 Clopper-Pearson low", lo, 0.376, 5e-4)
check("H4 Clopper-Pearson high", hi, 0.477, 5e-4)

# 6. H6: adiabatic pneumatic energy by integrating p dV along the adiabat
p0, pa, V0, g = 22.0e5, 1.01325e5, (560 - 400 / 1.240) * 1e-6, 1.4
V1 = V0 * (p0 / pa)**(1 / g)
W, _ = integrate.quad(lambda V: p0 * (V0 / V)**g, V0, V1)
check("H6 ullage (cm3)", V0 * 1e6, 237.4, 0.05)
check("H6 adiabatic expansion work, total (J)", W, 764, 1.0)

# 7. Ch6 command-link top event: series product of the three cold groups
QX, QO, QP = 1 - cold(2000), 1 - cold(1500), 1 - cold(750)
check("Ch6 command-link loss, cold spares", 1 - (1 - QX) * (1 - QO) * (1 - QP), 2.508503e-3, 5e-9)

# 8. Ch7 success run: deployments for 0.98 at 90 %, and the 20-deployment bound
check("Ch7/3 success-run n for 0.98 at 90 %", math.log(0.1) / math.log(0.98), 113.97, 0.005)
check("Ch7 20 deployments demonstrate R at 90 %", 0.1**(1 / 20), 0.891, 5e-4)

# 9. Ch7 conditional Weibull: first month after 500 h of test at effectiveness k = 0.5
a = 0.5 * 500 / 24.0
Rc = math.exp(-((a + 30) / eta)**beta + (a / eta)**beta)
check("Ch7 R(30 d) after 500 h, k=0.5", Rc, 0.804, 5e-4)
check("Ch7 R(30 d) untested", math.exp(-(30 / eta)**beta), 0.699, 5e-4)

# 10. Ch9 activation energy implied by EEE-INST-002 PEM burn-in rows (160 h @125 C, 1040 h @70 C)
kB = 8.617333e-5
Ea = kB * math.log(1040 / 160) / (1 / 343.15 - 1 / 398.15)
check("Ch9 implied Ea (eV)", Ea, 0.401, 5e-4)

# 11. Ch11 RDM of a 20 krad part against the 16.71 krad upper bound
check("Ch11 RDM 20 krad / 16.71 krad", 20 / (5.57 * 3.0), 1.197, 5e-4)

# 12. Ch11 SEFI reboots: P(more than 4 reboots in 3 y) at one per 100 days (Poisson tail)
mu = 1095.75 / 100
check("Ch11 P(emergency in 3 y)", 1 - stats.poisson.cdf(4, mu), 0.984, 5e-4)

# 13. Ch10/13 resistive heater at the OV flag
check("Ch10/13 heater power at 34.0 V (W)", 8.0 * (34.0 / 28.8)**2, 11.15, 0.005)

# 14. Ch15 battery cycles from the O1 period (dimensional route: days x min/day / min)
check("Ch15 battery cycles over 3 y", 1095.75 * 1440 / 94.49, 16699, 0.5)

# 15. H5 ceramic capacitor: minimum rating and stress ratio
check("H5 min rating (V)", 34.0 / 0.60, 56.7, 0.05)
check("H5 stress at 63 V", 34.0 / 63, 0.54, 0.005)

w = max(len(r[0]) for r in rows)
for name, mine, book, ok in rows:
    print(f"{name:{w}s}  independent {mine:.6g}  book {book:.6g}  {'OK' if ok else 'MISMATCH'}")
print(f"{sum(r[3] for r in rows)}/{len(rows)} agree")
