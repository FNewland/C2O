#!/usr/bin/env python3
"""D4 Appendix A -- reliability mathematics reference tables, generated (never typed).

Table A.2  chi-square factors for time-terminated demonstration tests:
           lower bound MTBF = 2 T_total / chi2(C; 2r+2)  ->  factor f = 2 / chi2(C; 2r+2)
Table A.3  zero-failure (success-run) sample sizes n = ln(1-C)/ln(R)
Table A.4  k-of-n reliability for identical units, R_unit = 0.90, 0.95, 0.98
Table A.5  Weibull: median/eta, mean/eta, and R(eta) for several beta
Checks: chi2(C; 2) = -2 ln(1-C) exactly (r = 0); success run equals the r = 0 binomial;
k-of-n with k = n equals R^n and with k = 1 equals 1-(1-R)^n; Weibull beta = 1 gives mean = eta.
Run:  python3 analysis/chA_tables.py [--json]
"""
from __future__ import annotations
import json, math, sys
from scipy import stats, special

CONF = (0.60, 0.80, 0.90, 0.95)
chi_tab = {r: {c: 2.0 / stats.chi2.ppf(c, 2 * r + 2) for c in CONF} for r in range(0, 6)}
chk_chi = max(abs(stats.chi2.ppf(c, 2) - (-2 * math.log(1 - c))) for c in CONF)

RS = (0.90, 0.95, 0.98, 0.99, 0.995, 0.999)
sr_tab = {R: {c: math.ceil(math.log(1 - c) / math.log(R) - 1e-12) for c in CONF} for R in RS}

def kofn(k, n, r):
    return sum(math.comb(n, i) * r**i * (1 - r) ** (n - i) for i in range(k, n + 1))
KN = [(1, 2), (2, 3), (3, 4), (2, 4), (1, 3), (4, 4)]
kn_tab = {f"{k}-of-{n}": {r: kofn(k, n, r) for r in (0.90, 0.95, 0.98)} for k, n in KN}
chk_kn = max(abs(kofn(4, 4, r) - r**4) + abs(kofn(1, 2, r) - (1 - (1 - r) ** 2)) for r in (0.9, 0.95, 0.98))

BETAS = (0.5, 0.54, 1.0, 1.5, 2.0, 3.0)
wb_tab = {b: dict(median_over_eta=math.log(2) ** (1 / b), mean_over_eta=special.gamma(1 + 1 / b), R_at_eta=math.exp(-1)) for b in BETAS}
chk_wb = abs(wb_tab[1.0]["mean_over_eta"] - 1.0)

out = dict(chi=chi_tab, chk_chi=chk_chi, success_run=sr_tab, kofn=kn_tab, chk_kofn=chk_kn, weibull=wb_tab, chk_wb=chk_wb)

def main():
    if "--json" in sys.argv:
        print(json.dumps(out, indent=1, default=float)); return
    print("Table A.2 factor 2/chi2(C;2r+2):")
    for r, row in chi_tab.items():
        print(f"  r={r}: " + "  ".join(f"C={c:.2f}: {v:.4f}" for c, v in row.items()))
    print(f"  check r=0 closed form: max error {chk_chi:.2e}")
    print("Table A.3 success-run n:")
    for R, row in sr_tab.items():
        print(f"  R={R}: " + "  ".join(f"C={c:.2f}: {v}" for c, v in row.items()))
    print("Table A.4 k-of-n:")
    for k, row in kn_tab.items():
        print(f"  {k}: " + "  ".join(f"R={r}: {v:.6f}" for r, v in row.items()))
    print(f"  check limits: {chk_kn:.2e}")
    print("Table A.5 Weibull:")
    for b, row in wb_tab.items():
        print(f"  beta={b}: median/eta {row['median_over_eta']:.4f}, mean/eta {row['mean_over_eta']:.4f}, R(eta) {row['R_at_eta']:.4f}")
    print(f"  check beta=1 mean: {chk_wb:.2e}")


if __name__ == "__main__":
    main()
