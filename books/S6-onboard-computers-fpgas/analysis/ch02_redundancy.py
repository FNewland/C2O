#!/usr/bin/env python3
"""S6 Chapter 2: reliability of single, hot-redundant and cold-redundant OBC pairs.

WE2.1 inputs (all ASSUMPTIONS until D4's parts-count value replaces them):
  lambda_a = 2000 FIT active (2.0e-6 /h), dormant factor k = 0.1, switch/detection
  coverage c = 0.99. Mission times: 2-year active phase (orbit.yaml comment) and
  3-year design life (eps.yaml design_life_years, series baseline sizing case).
Closed forms derived in Chapter 2 §2.2.3, checked by Monte Carlo and limiting cases.
Writes ch02_redundancy.json for the figure script.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
H_PER_YR = 8766.0                       # Julian year
LAM = 2000e-9                           # /h (2000 FIT)
K_DORM = 0.1
C = 0.99


def r_single(t, lam=LAM):
    return math.exp(-lam * t)


def r_hot(t, lam=LAM, c=C):
    """Two active units, primary carries the function; switch to the hot spare on failure."""
    e = math.exp(-lam * t)
    return e + c * e * (1 - e)


def r_standby(t, lam=LAM, k=K_DORM, c=C):
    """Primary active, spare dormant at k*lam, switch succeeds with probability c."""
    ld = k * lam
    e = math.exp(-lam * t)
    if ld == 0:
        return e * (1 + c * lam * t)
    return e * (1 + c * lam / ld * (1 - math.exp(-ld * t)))


def r_parallel_ideal(t, lam=LAM):
    e = math.exp(-lam * t)
    return 2 * e - e * e


def r_2oo3(t, lam=LAM):
    e = math.exp(-lam * t)
    return 3 * e**2 - 2 * e**3


def mttf_standby(lam=LAM, k=K_DORM, c=C):
    # integral of r_standby from 0 to inf
    ld = k * lam
    return 1 / lam + c * lam / ld * (1 / lam - 1 / (lam + ld))


def monte_carlo(t, n=2_000_000, seed=1, lam=LAM, k=K_DORM, c=C):
    rng = np.random.default_rng(seed)
    t1 = rng.exponential(1 / lam, n)            # primary life
    td = rng.exponential(1 / (k * lam), n)      # spare dormant life
    sw = rng.random(n) < c
    t2 = rng.exponential(1 / lam, n)            # spare active life after switch
    life = np.where((td > t1) & sw, t1 + t2, t1)
    p = np.mean(life > t)
    se = math.sqrt(p * (1 - p) / n)
    return p, se


out = {}
for yrs in (2.0, 3.0):
    t = yrs * H_PER_YR
    rs, rh, rc = r_single(t), r_hot(t), r_standby(t)
    mc, se = monte_carlo(t)
    out[f"{yrs:.0f}yr"] = dict(single=rs, hot=rh, cold=rc, mc=mc, mc_se=se,
                               ideal_parallel=r_parallel_ideal(t),
                               cold_perfect=r_standby(t, c=1.0),
                               cold_k0=r_standby(t, k=0.0),
                               two_of_three=r_2oo3(t))
    print(f"t = {yrs:.0f} yr = {t:.0f} h, lambda*t = {LAM*t:.4f}")
    print(f"  single string          R = {rs:.5f}   Q = {1-rs:.4e}")
    print(f"  hot pair  (c={C})       R = {rh:.5f}   Q = {1-rh:.4e}")
    print(f"  cold pair (k={K_DORM}, c={C}) R = {rc:.5f}   Q = {1-rc:.4e}")
    print(f"    Monte Carlo (2e6)    R = {mc:.5f} +/- {se:.5f}  (diff {rc-mc:+.5f} = {(rc-mc)/se:+.1f} sigma)")
    print(f"  cold pair, perfect switch c=1     R = {r_standby(t, c=1.0):.5f}")
    print(f"  cold pair, k=0 (no dormant fails) R = {r_standby(t, k=0.0):.5f}")
    print(f"  ideal active parallel (c=1)       R = {r_parallel_ideal(t):.5f}")
    print(f"  2-out-of-3 voting                 R = {r_2oo3(t):.5f}")
    print(f"  unreliability ratio single/cold   = {(1-rs)/(1-rc):.1f}")
    # limiting cases
    assert abs(r_standby(t, k=1.0) - r_hot(t)) < 1e-12, "k=1 must equal hot"
    assert abs(r_standby(t, c=0.0) - rs) < 1e-12, "c=0 must equal single"
    assert abs(r_hot(t, c=1.0) - r_parallel_ideal(t)) < 1e-12
print("Limiting cases: k=1 -> hot, c=0 -> single, hot(c=1) -> ideal parallel: pass")

# Switch-coverage sensitivity at 3 yr
t3 = 3 * H_PER_YR
print("\nCoverage sensitivity at 3 yr (k=0.1):")
for c in (1.0, 0.99, 0.95, 0.90, 0.0):
    print(f"  c = {c:4.2f}: R = {r_standby(t3, c=c):.5f}, Q = {1-r_standby(t3, c=c):.4e}")
# Q is dominated by (1-c)*(1-e) for small lam t: the pair's floor
q_floor = (1 - C) * (1 - math.exp(-LAM * t3))
print(f"Coverage floor (1-c)(1-e^-lt) at 3 yr = {q_floor:.4e} ({q_floor/(1-r_standby(t3)):.0%} of cold-pair Q)")
# Dormant factor sensitivity
print("Dormant-factor sensitivity at 3 yr (c=0.99):")
for k in (0.0, 0.1, 0.3, 1.0):
    print(f"  k = {k:3.1f}: R = {r_standby(t3, k=k):.5f}")
# Crossover: when does a 2-of-3 lose to single string? at R_single = 0.5
t_x = math.log(2) / LAM
print(f"\n2-of-3 vs single crossover t = ln2/lambda = {t_x:.0f} h = {t_x/H_PER_YR:.1f} yr")
print(f"MTTF single = {1/LAM:.3e} h ({1/LAM/H_PER_YR:.1f} yr); cold pair = {mttf_standby():.3e} h "
      f"({mttf_standby()/H_PER_YR:.1f} yr); 2oo3 = {5/(6*LAM):.3e} h ({5/(6*LAM)/H_PER_YR:.1f} yr)")
# MTTF check by numerical integration
ts = np.linspace(0, 40 / LAM, 400001)
num = np.trapezoid([r_standby(x) for x in ts[::100]], ts[::100])
print(f"MTTF cold pair by trapezoid integration: {num:.4e} h")

# Selection/switch logic as a series element (cross-strap SPOF), ASSUMPTION 100 FIT
LAM_SW = 100e-9
for yrs_ in (2.0, 3.0):
    t = yrs_ * H_PER_YR
    rsw = math.exp(-LAM_SW * t)
    print(f"Series switch {LAM_SW*1e9:.0f} FIT at {yrs_:.0f} yr: R_sw = {rsw:.5f}; pair x switch = {r_standby(t)*rsw:.5f}"
          f" (Q = {1-r_standby(t)*rsw:.4e})")

# curves for the figure
yrs = np.linspace(0, 15, 301)
curves = dict(years=yrs.tolist(),
              single=[r_single(y * H_PER_YR) for y in yrs],
              hot=[r_hot(y * H_PER_YR) for y in yrs],
              cold=[r_standby(y * H_PER_YR) for y in yrs],
              two_of_three=[r_2oo3(y * H_PER_YR) for y in yrs])
(HERE / "ch02_redundancy.json").write_text(json.dumps(dict(results=out, curves=curves), indent=1))

# ---------------- Problem answers ----------------
print("\nProblems")
t3 = 3 * H_PER_YR
print(f"P2.1 2-of-3 at 3 yr R = {r_2oo3(t3):.5f}")
print(f"P2.2 cold pair c=0.95 at 3 yr R = {r_standby(t3, c=0.95):.5f}")
target = r_hot(t3)
lo, hi = 0.0, 1.0
for _ in range(60):
    mid = (lo + hi) / 2
    if r_standby(t3, c=mid) < target:
        lo = mid
    else:
        hi = mid
print(f"P2.3 cold-pair coverage that matches the hot pair (c=0.99) at 3 yr: c = {hi:.4f}")
print(f"P2.7 pair x 100 FIT switch at 3 yr R = {r_standby(t3)*math.exp(-100e-9*t3):.5f}")
print(f"P2.8 MTTF cold pair {mttf_standby()/H_PER_YR:.1f} yr vs P(survive 3 yr) {r_standby(t3):.5f}")

# Small-x approximation of cold-pair unreliability (Chapter 2 eq. for Q)
x = LAM * t3
q_approx = (1 - C) * x + x**2 * (C * (1 + K_DORM / 2) - 0.5)
print(f"Small-x approximation Q = (1-c)x + x^2(c(1+k/2) - 1/2) = {q_approx:.3e} vs exact {1-r_standby(t3):.3e}"
      f" (x = {x:.4f}; error {(q_approx/(1-r_standby(t3))-1)*100:+.1f} %)")
print(f"Order-of-magnitude check: (lambda t)^2/2 at 3 yr = {x**2/2*100:.2f} %; single unit 1-e^-x = {(1-math.exp(-x))*100:.1f} %")
print(f"Q ratio c=0.95 vs c=0.99: {(1-r_standby(t3, c=0.95))/(1-r_standby(t3)):.2f}")
