#!/usr/bin/env python3
"""D4 Chapter 7 -- demonstration tests, Weibull analysis, acceleration and test hours.

  (a) success-run (zero-failure) sample sizes; one-failure plan; what n trials demonstrate
  (b) chi-square bounds for time-terminated tests (zero and r failures)
  (c) Weibull fit of synthetic censored CubeSat lifetimes drawn from the GSFC fit
      (beta 0.54, eta 200.25 d): maximum likelihood with right censoring, median-rank
      regression with Johnson's adjusted ranks; checks against scipy and seeded values
  (d) Arrhenius acceleration factors
  (e) functional test hours against first-month survival (equivalent-age model on the
      GSFC Weibull)

    python3 analysis/ch07_life_test.py [--json]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml
from scipy import optimize, stats

ROOT = Path(__file__).resolve().parents[3]
CFG = ROOT / "sim" / "configs" / "eosat1"
RATES = yaml.safe_load((ROOT / "design" / "configs" / "reliability_rates.yaml").read_text())
EPS = yaml.safe_load((CFG / "subsystems" / "eps.yaml").read_text())
HPY = 365.25 * 24
T = float(EPS["array_losses"]["design_life_years"]) * HPY
K_EV = 8.617333262e-5          # Boltzmann constant, eV/K (CODATA 2018)
BETA0, ETA0 = 0.54, 200.25     # KAMINSKIY-GSFC-2015, days

# ------------------------------------------------------------------ (a) success run
def n_success_run(R, C):
    return math.log(1 - C) / math.log(R)


def n_with_failures(R, C, r):
    """Smallest n with P(X <= r | n, 1-R) <= 1-C."""
    n = r + 1
    while stats.binom.cdf(r, n, 1 - R) > 1 - C:
        n += 1
    return n


R_dep = RATES["types"]["antenna"]["one_shot"]          # 0.98
sr = dict(R=R_dep, C=0.90, n_exact=n_success_run(R_dep, 0.90), n=math.ceil(n_success_run(R_dep, 0.90)),
          n_one_failure=n_with_failures(R_dep, 0.90, 1), n_C60=math.ceil(n_success_run(R_dep, 0.60)))
demo_by_n = {n: (1 - 0.90) ** (1 / n) for n in (5, 10, 20, 50)}
n_qual = 20                                                  # [ASSUMPTION] EM + spare release mechanism budget
sr["R_demonstrated_20"] = demo_by_n[20]
# one-shot solar wing 0.99
sr["n_wing_0p99"] = math.ceil(n_success_run(0.99, 0.90))

# ------------------------------------------------------------------ (b) chi-square
def lam_upper(Ttot, r, C):
    return stats.chi2.ppf(C, 2 * r + 2) / (2 * Ttot)


Ttot_claim = 10 * 1000.0
chi = dict(
    claim_mtbf_lower_60=1 / lam_upper(Ttot_claim, 0, 0.60),
    claim_mtbf_lower_90=1 / lam_upper(Ttot_claim, 0, 0.90),
    hours_needed_1e6_at_60=1e6 * stats.chi2.ppf(0.60, 2) / 2,
    hours_needed_1e6_at_90=1e6 * stats.chi2.ppf(0.90, 2) / 2,
)
lam_req = -math.log(0.98) / T                      # R(3 y) = 0.98
chi["lambda_req_per_h"] = lam_req
chi["Ttot_R098_C60"] = stats.chi2.ppf(0.60, 2) / (2 * lam_req)
chi["Ttot_R098_C60_one_failure"] = stats.chi2.ppf(0.60, 4) / (2 * lam_req)
chi["closed_form_check"] = -math.log(0.40) / lam_req     # zero-failure identity chi2(C,2)/2 = -ln(1-C)

# ------------------------------------------------------------------ (c) Weibull fit
rng = np.random.default_rng(20261207)
N = 120
life = ETA0 * rng.weibull(BETA0, N)                       # days
obs = rng.uniform(0, 2500, N)                             # [ASSUMPTION] staggered launches, 2500 d study window
t = np.minimum(life, obs)
failed = life <= obs
n_fail = int(failed.sum())


def mle_weibull(t, d):
    """Right-censored Weibull MLE: solve the profile equation for beta, eta in closed form."""
    t = np.asarray(t, float); d = np.asarray(d, bool)
    r = d.sum(); lt = np.log(t)

    def g(b):
        tb = t ** b
        return (tb * lt).sum() / tb.sum() - 1 / b - lt[d].mean()

    b = optimize.brentq(g, 0.05, 20.0)
    eta = ((t ** b).sum() / r) ** (1 / b)
    return b, eta


def loglik(b, eta, t, d):
    z = (t / eta) ** b
    return (d * (np.log(b / eta) + (b - 1) * np.log(t / eta))).sum() - z.sum()


def fisher_ci(b, eta, t, d, conf=0.90):
    """Observed information in (ln b, ln eta); normal CI on the log scale."""
    x0 = np.array([math.log(b), math.log(eta)])
    f = lambda x: -loglik(math.exp(x[0]), math.exp(x[1]), t, d)
    h = 1e-4
    H = np.zeros((2, 2))
    for i in range(2):
        for j in range(2):
            e_i = np.eye(2)[i] * h; e_j = np.eye(2)[j] * h
            H[i, j] = (f(x0 + e_i + e_j) - f(x0 + e_i - e_j) - f(x0 - e_i + e_j) + f(x0 - e_i - e_j)) / (4 * h * h)
    cov = np.linalg.inv(H)
    z = stats.norm.ppf(0.5 + conf / 2)
    se = np.sqrt(np.diag(cov))
    return ((math.exp(x0[0] - z * se[0]), math.exp(x0[0] + z * se[0])),
            (math.exp(x0[1] - z * se[1]), math.exp(x0[1] + z * se[1])))


def rank_regression(t, d):
    """Johnson adjusted ranks + Benard's median rank; least squares of y = ln(-ln(1-F)) on x = ln t."""
    order = np.argsort(t)
    ts, ds = np.asarray(t)[order], np.asarray(d)[order]
    n = len(ts); prev = 0.0; xs = []; ys = []
    for i, (ti, di) in enumerate(zip(ts, ds)):
        rev = n - i                                # reverse rank
        if di:
            inc = (n + 1 - prev) / (1 + rev)
            prev = prev + inc
            F = (prev - 0.3) / (n + 0.4)
            xs.append(math.log(ti)); ys.append(math.log(-math.log(1 - F)))
    xs = np.array(xs); ys = np.array(ys)
    slope, icept = np.polyfit(xs, ys, 1)
    beta = slope; eta = math.exp(-icept / slope)
    return beta, eta, xs, ys, prev


b_mle, e_mle = mle_weibull(t, failed)
ci_b, ci_e = fisher_ci(b_mle, e_mle, t, failed)
b_rr, e_rr, xs, ys, _ = rank_regression(t, failed)
# check 1: uncensored sample -> our MLE vs scipy
b_u, e_u = mle_weibull(life, np.ones(N, bool))
c_sp, loc_sp, s_sp = stats.weibull_min.fit(life, floc=0)
# check 2: did the CI cover the seeded values?
covers = (ci_b[0] <= BETA0 <= ci_b[1]) and (ci_e[0] <= ETA0 <= ci_e[1])
# derived quantities from the MLE fit
R1y_mle = math.exp(-(365.25 / e_mle) ** b_mle)
med_mle = e_mle * math.log(2) ** (1 / b_mle)
# coverage study: repeat fit on 400 synthetic data sets, how often 90 % CI covers beta
cov_hits = 0; n_rep = 400; rng2 = np.random.default_rng(7)
for _ in range(n_rep):
    lf = ETA0 * rng2.weibull(BETA0, N); ob = rng2.uniform(0, 2500, N)
    tt = np.minimum(lf, ob); dd = lf <= ob
    bb, ee = mle_weibull(tt, dd)
    cb, _ = fisher_ci(bb, ee, tt, dd)
    cov_hits += cb[0] <= BETA0 <= cb[1]
coverage_beta = cov_hits / n_rep

# small hand data set for the problems: 8 units, 3 suspensions (hours)
hand_t = np.array([150., 340., 560., 800., 1130., 1500., 1500., 1500.])
hand_d = np.array([1, 1, 1, 1, 1, 0, 0, 0], bool)
hb, he = mle_weibull(hand_t, hand_d)
hrb, hre, _, _, _ = rank_regression(hand_t, hand_d)
# complete data set for problem (hand plot), 6 failures
comp_t = np.array([16., 34., 53., 75., 93., 120.])
cb_rr, ce_rr, _, _, _ = rank_regression(comp_t, np.ones(6, bool))

# ------------------------------------------------------------------ (d) Arrhenius
def af(ea, tu_c, tt_c):
    return math.exp(ea / K_EV * (1 / (tu_c + 273.15) - 1 / (tt_c + 273.15)))


arr = dict(af_07_25_85=af(0.7, 25, 85), af_04_25_85=af(0.4, 25, 85), af_10_25_85=af(1.0, 25, 85),
           af_07_15_50=af(0.7, 15, 50))
arr["hours_equiv_3y_at_85_07"] = T / arr["af_07_25_85"]

# ------------------------------------------------------------------ (e) test hours
def r_month(t0_h, k=1.0, beta=BETA0, eta_d=ETA0, window_d=30.0):
    a = k * t0_h / 24.0
    return math.exp(-(((a + window_d) / eta_d) ** beta - (a / eta_d) ** beta))


def hours_for(target, k):
    return optimize.brentq(lambda h: r_month(h, k) - target, 0.0, 1e7)


th = dict(r_month_0=r_month(0.0))
th["table"] = {k: {h: r_month(h, k) for h in (0, 100, 300, 500, 1000, 2000)} for k in (1.0, 0.5, 0.25)}
th["h_for_090"] = {k: hours_for(0.90, k) for k in (1.0, 0.5, 0.25)}
th["h_for_095"] = {k: hours_for(0.95, k) for k in (1.0, 0.5, 0.25)}
th["R1y_given_500h_k05"] = math.exp(-(((0.5 * 500 / 24 + 365.25) / ETA0) ** BETA0 - ((0.5 * 500 / 24) / ETA0) ** BETA0))
th["R1y_0"] = math.exp(-((365.25 / ETA0) ** BETA0))
# constant-rate comparison: predicted system FIT sum from H1 single-string blocks is not needed;
# use the H1 one-year value to back out an equivalent constant rate
R1y_H1 = 0.929808
lam_eq = -math.log(R1y_H1) / HPY
th["r_month_constant_rate"] = math.exp(-lam_eq * 30 * 24)
# burn-in calendar
th["weeks_1000h_247"] = 1000 / (24 * 7)
th["weeks_1000h_8x5"] = 1000 / (8 * 5)

res = dict(T_h=T, success_run=sr, demo_by_n=demo_by_n, chi2=chi,
           weibull=dict(N=N, n_fail=n_fail, n_censored=N - n_fail, mle=(b_mle, e_mle), ci90_beta=ci_b, ci90_eta=ci_e,
                        rank_reg=(b_rr, e_rr), uncensored_mle=(b_u, e_u), scipy=(c_sp, s_sp), covers_seed=covers,
                        R1y_mle=R1y_mle, median_mle=med_mle, coverage_beta_90=coverage_beta,
                        hand=dict(mle=(hb, he), rr=(hrb, hre)), complete=dict(rr=(cb_rr, ce_rr))),
           arrhenius=arr, test_hours=th)

if "--json" in sys.argv and __name__ == "__main__":
    print(json.dumps(res, indent=1, default=float))
    sys.exit(0)

print(f"(a) success run R={R_dep} C=0.90: n = {sr['n_exact']:.2f} -> {sr['n']}; one failure allowed: {sr['n_one_failure']};"
      f" at C=0.60: {sr['n_C60']}; wing R=0.99: {sr['n_wing_0p99']}")
print("    R demonstrated at 90 % by n successes:", {n: round(r, 4) for n, r in demo_by_n.items()})
print(f"(b) 10 x 1000 h, 0 failures: MTBF lower {chi['claim_mtbf_lower_60']:.0f} h (60 %), {chi['claim_mtbf_lower_90']:.0f} h (90 %);"
      f" to show 1e6 h: {chi['hours_needed_1e6_at_60']:.3g} h (60 %), {chi['hours_needed_1e6_at_90']:.3g} h (90 %)")
print(f"    R(3 y)=0.98 -> lambda {lam_req:.3e}/h; zero-failure test at 60 %: {chi['Ttot_R098_C60']:.4g} unit-h "
      f"(identity {chi['closed_form_check']:.4g}); one failure: {chi['Ttot_R098_C60_one_failure']:.4g}")
print(f"(c) N={N}, failures {n_fail}, censored {N-n_fail}")
print(f"    MLE beta {b_mle:.3f} [{ci_b[0]:.3f}, {ci_b[1]:.3f}], eta {e_mle:.1f} d [{ci_e[0]:.1f}, {ci_e[1]:.1f}] (90 %); covers seed: {covers}")
print(f"    rank regression beta {b_rr:.3f}, eta {e_rr:.1f} d")
print(f"    uncensored: our MLE ({b_u:.4f}, {e_u:.2f}) vs scipy ({c_sp:.4f}, {s_sp:.2f})")
print(f"    from MLE: R(1 y) {R1y_mle:.3f}, median {med_mle:.1f} d; 90 % CI coverage of beta over {n_rep} reps: {coverage_beta:.3f}")
print(f"    hand set (5 failures, 3 suspensions): MLE ({hb:.3f}, {he:.0f} h), RR ({hrb:.3f}, {hre:.0f} h); complete 6: RR ({cb_rr:.3f}, {ce_rr:.1f})")
print(f"(d) AF 0.7 eV 25->85 C {arr['af_07_25_85']:.1f}; 0.4 eV {arr['af_04_25_85']:.1f}; 1.0 eV {arr['af_10_25_85']:.1f};"
      f" 0.7 eV 15->50 C {arr['af_07_15_50']:.1f}; 3 y at 85 C, 0.7 eV = {arr['hours_equiv_3y_at_85_07']:.0f} h")
print(f"(e) first-month survival with no test: {th['r_month_0']:.3f}; constant-rate model: {th['r_month_constant_rate']:.4f}")
for k, row in th["table"].items():
    print(f"    k={k}: " + ", ".join(f"{h} h -> {r:.3f}" for h, r in row.items()))
print("    hours for 0.90:", {k: round(v) for k, v in th["h_for_090"].items()})
print("    hours for 0.95:", {k: round(v) for k, v in th["h_for_095"].items()})
print(f"    R(1 y) no test {th['R1y_0']:.3f}; after 500 h at k=0.5 {th['R1y_given_500h_k05']:.3f}")
print(f"    1000 h burn-in: {th['weeks_1000h_247']:.1f} weeks at 24/7, {th['weeks_1000h_8x5']:.0f} weeks at 8 h x 5 d")

print(f"extra: units for 3 y each = {chi['Ttot_R098_C60']/T:.1f}; 20 units -> {chi['Ttot_R098_C60']/20:.0f} h = {chi['Ttot_R098_C60']/20/HPY:.1f} y; "
      f"500 h x AF15-50 = {500*arr['af_07_15_50']:.0f} h = {500*arr['af_07_15_50']/(HPY/12):.1f} months")
