#!/usr/bin/env python3
"""D4 Chapter 2: the reliability functions, worked on EOSAT-1 and on the GSFC CubeSat data.

    python3 analysis/ch02_distributions.py [--json]

2A  unit conversions: FIT, failures per 1e6 h, MTBF; OBC single unit over the design life;
    first-order check R ~ 1 - lambda T
2B  R(MTBF) = e^-1; a 120 000 h wheel at 1, 3, 5 years (D1 problem data)
2C  Weibull (Kaminskiy 2015, beta 0.54, eta 200.25 d): R at 30, 365.25, 1000 d vs the
    Kaplan-Meier values read from the report's Table 6-1; median, mean, hazard ratio;
    constant-rate model with the same median; numerical-integration checks
2D  Weibull rank regression on the three Kaplan-Meier points (recover beta, eta)
2E  duty cycle: S-band transmitter at the duty from sim/tools/power_budget.py contact
    statistics (analysis/data/ch03_power_budget.json) with the dormant ratio 0.1
2F  the C2O planning-rate table as MTBF and R(3 y)
2G  lognormal example: median 10 y, sigma 0.5 (wear-out of a mechanism) [illustrative]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml
from scipy import integrate, special, stats

VOL = Path(__file__).resolve().parents[1]
ROOT = VOL.parents[1]
RATES = ROOT / "design" / "configs" / "reliability_rates.yaml"
EPS = ROOT / "sim" / "configs" / "eosat1" / "subsystems" / "eps.yaml"
PB = VOL / "analysis" / "data" / "ch03_power_budget.json"
HPY = 365.25 * 24.0

rates = yaml.safe_load(RATES.read_text(encoding="utf-8"))
eps = yaml.safe_load(EPS.read_text(encoding="utf-8"))
T = float(eps["array_losses"]["design_life_years"]) * HPY
DORMANT = float(rates["dormant_ratio"])

BETA, ETA = 0.54, 200.25          # Kaminskiy (GSFC) 2015, Fig. 6-2 (beta 0.5396 printed; 0.54 in text)
KM = {30: 0.60, 365: 0.34, 1000: 0.19}   # approximate, read from Table 6-1 of the same report
KM_MEDIAN = 110.0


def weib_R(t, b=BETA, e=ETA):
    return math.exp(-((t / e) ** b))


def weib_h(t, b=BETA, e=ETA):
    return (b / e) * (t / e) ** (b - 1)


def report() -> dict:
    r: dict = {}
    fit_obc = float(rates["types"]["obc"]["fit"])
    lam = fit_obc * 1e-9
    r["2A"] = {"fit": fit_obc, "per_1e6h": fit_obc / 1000, "lambda_per_h": lam, "MTBF_h": 1 / lam,
               "MTBF_y": 1 / lam / HPY, "T_h": T, "lamT": lam * T, "R": math.exp(-lam * T),
               "R_first_order": 1 - lam * T,
               "rel_err_pct": 100 * (math.exp(-lam * T) - (1 - lam * T)) / math.exp(-lam * T)}
    mt = 120_000.0
    r["2B"] = {"R_at_MTBF": math.exp(-1), "F_at_MTBF": 1 - math.exp(-1),
               "wheel": {y: math.exp(-y * HPY / mt) for y in (1, 3, 5)},
               "t_for_R095_h": -mt * math.log(0.95), "t_for_R095_y": -mt * math.log(0.95) / HPY}
    med = ETA * math.log(2) ** (1 / BETA)
    mean = ETA * special.gamma(1 + 1 / BETA)
    mean_num, _ = integrate.quad(lambda t: weib_R(t), 0, np.inf, limit=500)
    F_num, _ = integrate.quad(lambda t: weib_h(t) * weib_R(t), 0, 365.25, limit=500)
    lam_med = math.log(2) / KM_MEDIAN
    r["2C"] = {"R30": weib_R(30), "R365": weib_R(365.25), "R1000": weib_R(1000), "R_eta": weib_R(ETA),
               "KM": KM, "median": med, "median_vs_KM_pct": 100 * (med - KM_MEDIAN) / KM_MEDIAN,
               "mean": mean, "mean_numeric": mean_num, "F365_numeric": F_num, "F365_closed": 1 - weib_R(365.25),
               "h30_over_h365": weib_h(30) / weib_h(365), "h_30_per_day": weib_h(30), "h_365_per_day": weib_h(365),
               "exp_same_median_R30": math.exp(-lam_med * 30), "exp_same_median_R365": math.exp(-lam_med * 365),
               "exp_same_median_R1000": math.exp(-lam_med * 1000), "exp_mtbf_d": 1 / lam_med}
    x = np.log(np.array(list(KM.keys()), float))
    y = np.log(-np.log(np.array(list(KM.values()))))
    slope, icpt, rr, *_ = stats.linregress(x, y)
    r["2D"] = {"beta_hat": slope, "eta_hat": math.exp(-icpt / slope), "r2": rr**2,
               "R365_hat": math.exp(-((365.25 / math.exp(-icpt / slope)) ** slope))}
    if PB.exists():
        duty = json.loads(PB.read_text(encoding="utf-8"))["contact_stats"]["tx_duty_with_hold"]
    else:
        duty = float("nan")
    ft = float(rates["types"]["transceiver"]["fit"]) * 1e-9
    lam_cal_dorm = ft * (duty + (1 - duty) * DORMANT)
    r["2E"] = {"duty": duty, "lambda_op": ft, "R_calendar_always_on": math.exp(-ft * T),
               "R_operating_only": math.exp(-ft * duty * T), "R_with_dormant": math.exp(-lam_cal_dorm * T),
               "lambda_eff_fit": lam_cal_dorm * 1e9, "op_hours": duty * T}
    l1 = 1000e-9; D = 0.25
    r["2E_problem"] = {"R_always_on": math.exp(-l1 * T), "R_operating_only": math.exp(-l1 * D * T),
                       "R_with_dormant": math.exp(-l1 * (D + (1 - D) * DORMANT) * T)}
    tbl = {}
    for k, v in rates["types"].items():
        f = float(v["fit"]); shot = float(v.get("one_shot", 1.0))
        tbl[k] = {"fit": f, "MTBF_h": 1e9 / f, "MTBF_y": 1e9 / f / HPY, "R3": math.exp(-f * 1e-9 * T),
                  "R3_with_shot": shot * math.exp(-f * 1e-9 * T)}
    r["2F"] = tbl
    # EOSAT-1 single-string prediction as an equivalent constant hazard, against the GSFC hazard
    import importlib.util as _ilu
    _sp = _ilu.spec_from_file_location("ch03", VOL / "analysis" / "ch03_rbd_eosat1.py")
    _ch3 = _ilu.module_from_spec(_sp); _sp.loader.exec_module(_ch3)
    rss = _ch3.system_r(redundant=False)[0]
    lam_ss_d = -math.log(rss) / T * 24.0
    r["2H"] = {"R3_single_string": rss, "lambda_eq_per_day": lam_ss_d, "lambda_eq_fit": -math.log(rss) / T * 1e9,
               "h_gsfc_365_over_lambda_eq": weib_h(365) / lam_ss_d, "h_gsfc_1096_over_lambda_eq": weib_h(1096) / lam_ss_d}
    mu, s = math.log(10.0), 0.5
    ln = stats.lognorm(s=s, scale=math.exp(mu))
    r["2G"] = {"R3": float(ln.sf(3.0)), "R5": float(ln.sf(5.0)), "R10": float(ln.sf(10.0)),
               "mean_y": float(ln.mean()), "h3": float(ln.pdf(3) / ln.sf(3)), "h10": float(ln.pdf(10) / ln.sf(10))}
    return r


def main():
    r = report()
    if "--json" in sys.argv:
        print(json.dumps(r, indent=1)); return
    a = r["2A"]
    print(f"2A OBC {a['fit']:.0f} FIT = {a['per_1e6h']} /1e6 h; MTBF {a['MTBF_h']:.0f} h = {a['MTBF_y']:.1f} y; "
          f"lamT {a['lamT']:.4f}; R {a['R']:.4f}; 1-lamT {a['R_first_order']:.4f}; err {a['rel_err_pct']:.3f} %")
    b = r["2B"]
    print(f"2B R(MTBF) {b['R_at_MTBF']:.4f}; wheel 120 000 h: " +
          ", ".join(f"{y} y {v:.4f}" for y, v in b["wheel"].items()) +
          f"; R=0.95 reached at {b['t_for_R095_h']:.0f} h = {b['t_for_R095_y']:.2f} y")
    c = r["2C"]
    print(f"2C Weibull R30 {c['R30']:.3f} R365 {c['R365']:.3f} R1000 {c['R1000']:.3f} R(eta) {c['R_eta']:.3f}; KM {c['KM']}")
    print(f"   median {c['median']:.1f} d ({c['median_vs_KM_pct']:+.1f} % vs KM 110); mean {c['mean']:.1f} d "
          f"(numeric {c['mean_numeric']:.1f}); F365 numeric {c['F365_numeric']:.4f} closed {c['F365_closed']:.4f}")
    print(f"   h30/h365 {c['h30_over_h365']:.2f}; h30 {c['h_30_per_day']:.5f}/d; h365 {c['h_365_per_day']:.5f}/d")
    print(f"   exponential with KM median: MTBF {c['exp_mtbf_d']:.0f} d; R30 {c['exp_same_median_R30']:.3f} "
          f"R365 {c['exp_same_median_R365']:.3f} R1000 {c['exp_same_median_R1000']:.4f}")
    d = r["2D"]
    print(f"2D regression on KM points: beta {d['beta_hat']:.3f}, eta {d['eta_hat']:.0f} d, r2 {d['r2']:.4f}, "
          f"R365 {d['R365_hat']:.3f}")
    e = r["2E"]
    print(f"2E TX duty {e['duty']:.3f}; R always-on {e['R_calendar_always_on']:.4f}; operating-only "
          f"{e['R_operating_only']:.4f}; with dormant {e['R_with_dormant']:.4f} (lambda_eff {e['lambda_eff_fit']:.0f} FIT;"
          f" {e['op_hours']:.0f} op h)")
    ep = r["2E_problem"]
    print(f"2E problem (1000 FIT, 25 % duty): always on {ep['R_always_on']:.4f}; operating only {ep['R_operating_only']:.5f};"
          f" with dormant {ep['R_with_dormant']:.5f}")
    print("2F planning table:")
    for k, v in r["2F"].items():
        print(f"   {k:15s} {v['fit']:6.0f} FIT  MTBF {v['MTBF_h']:12.0f} h = {v['MTBF_y']:8.1f} y  R3 {v['R3']:.4f}"
              f"  with one-shot {v['R3_with_shot']:.4f}")
    g = r["2G"]
    print(f"2G lognormal median 10 y sigma 0.5: R3 {g['R3']:.4f} R5 {g['R5']:.4f} R10 {g['R10']:.3f} mean {g['mean_y']:.2f} y;"
          f" h(3 y) {g['h3']:.4f}/y h(10 y) {g['h10']:.3f}/y")
    a2, e2, f2 = r["2A"], r["2E"], r["2F"]["antenna"]
    print(f"2R ratios: MTBF/T {a2['MTBF_h']/a2['T_h']:.1f}; mean/median {c['mean']/c['median']:.2f};"
          f" TX unreliability always-on/with-dormant {(1-e2['R_calendar_always_on'])/(1-e2['R_with_dormant']):.2f};"
          f" antenna deploy/operate unreliability {0.02/(1-f2['R3']):.1f}; lognormal h10/h3 {g['h10']/g['h3']:.1f}")
    hh = r["2H"]
    print(f"2H single-string equivalent constant hazard {hh['lambda_eq_per_day']:.2e}/d = {hh['lambda_eq_fit']:.0f} FIT;"
          f" GSFC hazard at 1 y is {hh['h_gsfc_365_over_lambda_eq']:.1f}x, at 3 y {hh['h_gsfc_1096_over_lambda_eq']:.1f}x")


if __name__ == "__main__":
    main()
