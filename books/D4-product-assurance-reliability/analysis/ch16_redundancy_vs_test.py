#!/usr/bin/env python3
"""D4 Chapter 16 -- tailoring PA for CubeSats: the evidence and the redundancy-or-test trade.

1. Census and survival numbers from the open studies, with binomial (Wilson) intervals where
   counts are published: Swartwout 2013, Kaminskiy (GSFC) 2015, Jacklin 2019.
2. Redundancy: effect of a second (cold) magnetometer on the H1 mission-success reliability,
   and of the whole redundant architecture (H1 0.830 vs 0.629 single string).
3. Test time: the Chapter 7 equivalent-age model on the GSFC Weibull (imported from
   analysis/ch07_life_test.py), used for first-month, first-year and three-year survival.
4. The trade on a common measure. [ASSUMPTION A16-1] The GSFC Weibull describes the field
   survival of a CubeSat of EOSAT-1's class with the baseline architecture; an architecture
   change scales it by the ratio of RBD reliabilities at the same time (independent
   mechanisms, multiplicative). Breakeven: flatsat hours that buy the same gain.
Run:  python3 analysis/ch16_redundancy_vs_test.py [--json]
"""
from __future__ import annotations
import contextlib, io, json, math, sys
from pathlib import Path
from scipy import optimize

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True  # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(HERE))
with contextlib.redirect_stdout(io.StringIO()):
    import ch07_life_test as c7                                       # noqa: E402

HPY = 365.25 * 24
T3 = 3.0 * HPY
BETA, ETA = c7.BETA0, c7.ETA0                 # 0.54, 200.25 d (KAMINSKIY-GSFC-2015)
R_H1_3Y, R_H1_1Y, R_SS_3Y = 0.830295, 0.929808, 0.629318   # NUMBERS.md H1

def wilson(k, n, z=1.959964):
    p = k / n; d = 1 + z * z / n
    cc = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, cc - h, cc + h

# ---- 1. census
census = {
    "Swartwout 2013, first 13 CubeSats: failed": wilson(9, 13),
    "Swartwout 2013, first 36: survived launch and operated": wilson(8, 36),
    "Swartwout 2013, failures that were university-led": wilson(27, 34),
    "Kaminskiy 2015, launch success": wilson(62, 96),
    "Jacklin 2019, 2000-2008 failed or partly failed": wilson(round(0.286 * 139), 139),
    "Jacklin 2019, 2009-2016 failed or partly failed": wilson(round(0.426 * 383), 383),
}
# two-proportion z test, Jacklin periods
k1, n1, k2, n2 = round(0.286 * 139), 139, round(0.426 * 383), 383
pp = (k1 + k2) / (n1 + n2)
z_j = (k2 / n2 - k1 / n1) / math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
p_j = math.erfc(abs(z_j) / math.sqrt(2))     # two-sided

# ---- 2. redundancy
def r_exp(fit, t): return math.exp(-fit * 1e-9 * t)
def r_cold(fit, t, d=0.1):
    l = fit * 1e-9
    return math.exp(-l * t) * (1 + (1 - math.exp(-d * l * t)) / d)
FIT_MAG = 1000.0                                 # X2
mag_ratio_3y = r_cold(FIT_MAG, T3) / r_exp(FIT_MAG, T3)
mag_ratio_1y = r_cold(FIT_MAG, HPY) / r_exp(FIT_MAG, HPY)
R_3y_2mag = R_H1_3Y * mag_ratio_3y
dR_mag_3y = R_3y_2mag - R_H1_3Y
arch_ratio_3y = R_H1_3Y / R_SS_3Y

# ---- 3. test time (Chapter 7 model)
def r_window(h, window_d, k):
    a = k * h / 24.0
    return math.exp(-(((a + window_d) / ETA) ** BETA - (a / ETA) ** BETA))
R1m0 = r_window(0, 30, 1.0); R1y0 = r_window(0, 365.25, 1.0); R3y0 = r_window(0, 1095.75, 1.0)
tests = {k: {h: (r_window(h, 30, k), r_window(h, 365.25, k), r_window(h, 1095.75, k)) for h in (0, 250, 500, 1000, 2000)}
         for k in (1.0, 0.5, 0.25)}
assert abs(R1m0 - c7.r_month(0.0)) < 1e-12                          # same model as Chapter 7

# ---- 4. the trade on the composite measure (A16-1)
def hours_for_ratio(ratio, window_d, k):
    base = r_window(0, window_d, 1.0)
    return optimize.brentq(lambda h: r_window(h, window_d, k) / base - ratio, 0.0, 1e8)
h_mag_3y = {k: hours_for_ratio(mag_ratio_3y, 1095.75, k) for k in (1.0, 0.5, 0.25)}
h_mag_1y = {k: hours_for_ratio(mag_ratio_1y, 365.25, k) for k in (1.0, 0.5, 0.25)}
h_arch_3y = {k: hours_for_ratio(arch_ratio_3y, 1095.75, k) for k in (1.0, 0.5, 0.25)}
comp = {  # composite 3-year success probability: field(3y; h) x RBD ratio
    "baseline, no test": R3y0,
    "baseline + 500 h (k=0.5)": r_window(500, 1095.75, 0.5),
    "second magnetometer, no test": R3y0 * mag_ratio_3y,
    "second magnetometer + 500 h (k=0.5)": r_window(500, 1095.75, 0.5) * mag_ratio_3y,
    "single string, no test": R3y0 / arch_ratio_3y,
    "single string + 500 h (k=0.5)": r_window(500, 1095.75, 0.5) / arch_ratio_3y,
}
weeks_500_247 = 500 / 168

# ---- problem answers
mag_hot_3y = 1 - (1 - r_exp(FIT_MAG, T3)) ** 2
R_3y_2mag_hot = R_H1_3Y * mag_hot_3y / r_exp(FIT_MAG, T3)

w_26_40 = wilson(26, 40)
mppt_ratio_3y = r_cold(750.0, T3) / r_exp(750.0, T3)          # Problem 16.3 (X2 EPS split)
h_mppt_3y = {k: hours_for_ratio(mppt_ratio_3y, 1095.75, k) for k in (1.0, 0.5, 0.25)}
z_a, z_b = 1.959964, 0.841621                                  # 95 % two-sided, 80 % power
n_per_group = (z_a + z_b) ** 2 * 2 * 0.25 / 0.10 ** 2
weeks_arch_k05 = h_arch_3y[0.5] / 168
w_n35 = wilson(17.5, 35)
halfwidth_n35 = (w_n35[2] - w_n35[1]) / 2

out = dict(mppt_ratio_3y=mppt_ratio_3y, h_mppt_3y=h_mppt_3y, n_per_group=n_per_group, weeks_arch_k05=weeks_arch_k05, w_26_40=w_26_40, halfwidth_n35=halfwidth_n35, census={k: v for k, v in census.items()}, z_jacklin=z_j, p_jacklin=p_j,
           mag_ratio_3y=mag_ratio_3y, mag_ratio_1y=mag_ratio_1y, R_3y_2mag=R_3y_2mag, dR_mag_3y=dR_mag_3y,
           R_3y_2mag_hot=R_3y_2mag_hot, arch_ratio_3y=arch_ratio_3y, R1m0=R1m0, R1y0=R1y0, R3y0=R3y0,
           tests=tests, h_mag_3y=h_mag_3y, h_mag_1y=h_mag_1y, h_arch_3y=h_arch_3y, composite=comp,
           weeks_500_247=weeks_500_247)

def main():
    if "--json" in sys.argv:
        print(json.dumps(out, indent=1, default=float)); return
    for k, (p, lo, hi) in census.items():
        print(f"{k}: {p:.3f} [{lo:.3f}, {hi:.3f}]")
    print(f"Jacklin 2000-08 vs 2009-16: z = {z_j:.2f}, two-sided p = {p_j:.4f}")
    print(f"second magnetometer (cold, d=0.1): ratio 3 y {mag_ratio_3y:.5f}, 1 y {mag_ratio_1y:.5f}; R(3 y) {R_H1_3Y:.3f} -> {R_3y_2mag:.3f} (+{dR_mag_3y:.3f}); hot pair -> {R_3y_2mag_hot:.3f}")
    print(f"redundant / single-string architecture at 3 y: {arch_ratio_3y:.3f}")
    print(f"field survival, no test: 1 month {R1m0:.3f}, 1 year {R1y0:.3f}, 3 years {R3y0:.3f}")
    for k, row in tests.items():
        print(f"  k={k}: " + "; ".join(f"{h} h -> {a:.3f}/{b:.3f}/{cc:.3f}" for h, (a, b, cc) in row.items()))
    print("hours equal to the second magnetometer at 3 y:", {k: round(v) for k, v in h_mag_3y.items()})
    print("hours equal to the second magnetometer at 1 y:", {k: round(v) for k, v in h_mag_1y.items()})
    print("hours equal to the whole redundant architecture at 3 y:", {k: round(v) for k, v in h_arch_3y.items()})
    for k, v in comp.items():
        print(f"  composite 3-y success, {k}: {v:.3f}")
    print(f"problems: Wilson 26/40 = {w_26_40[0]:.3f} [{w_26_40[1]:.3f}, {w_26_40[2]:.3f}]; half-width at p=0.5, n=35: {halfwidth_n35:.3f}")
    print(f"problems: MPPT cold pair ratio {mppt_ratio_3y:.4f}, hours {dict((k, round(v)) for k, v in h_mppt_3y.items())}; n per group {n_per_group:.0f}; architecture hours at k=0.5 = {weeks_arch_k05:.1f} weeks")
    print(f"500 h at 24/7 = {weeks_500_247:.1f} weeks")


if __name__ == "__main__":
    main()
