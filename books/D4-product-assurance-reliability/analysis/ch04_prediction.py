#!/usr/bin/env python3
"""D4 Chapter 4: reliability prediction, allocation and the field-data gap.

    python3 analysis/ch04_prediction.py [--json]

4A  prediction against the record: EOSAT-1 R(1 y) from the Chapter 3 RBD vs the GSFC
    Weibull and Kaplan-Meier survival of launched CubeSats; launch success folded in
4B  Jacklin (2019) failure fractions with Wilson and Clopper-Pearson intervals; test of the
    rise from 2000-2008 to 2009-2016 (two-proportion z test and Fisher exact test)
4C  allocation of R(3 y) >= 0.80 to six subsystems: equal apportionment and ARINC-type
    (failure-rate weighted) apportionment, against the predicted subsystem values
4D  the SpaceCDF Tier-2 heritage chain (design/.../tier2/reliability.py rates) for EOSAT-1,
    against the block-level RBD
4E  temperature adjustment of a planning rate (Arrhenius), EPS/PDM board at the configured
    avionics temperatures; effect on R(3 y) of the avionics running hot
4F  Bayesian (gamma-Poisson) update of a planning rate with field experience
4G  success-run bound for a fleet with no failures (problem data)
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path

from scipy import stats

VOL = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ch03", VOL / "analysis" / "ch03_rbd_eosat1.py")
ch03 = importlib.util.module_from_spec(spec); spec.loader.exec_module(ch03)
HPY = ch03.HPY
T = ch03.T
K_B = 8.617333262e-5     # eV/K (CODATA 2018)


def wilson(x, n, z=1.959964):
    ph = x / n
    c = (ph + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def clopper(x, n, a=0.05):
    lo = stats.beta.ppf(a / 2, x, n - x + 1) if x > 0 else 0.0
    hi = stats.beta.ppf(1 - a / 2, x + 1, n - x) if x < n else 1.0
    return float(lo), float(hi)


SUBSYS = {
    "Structure, harness and thermal": ["structure", "harness", "thermal hardware"],
    "EPS": ["EPS control/MPPT", "PDM A/B", "battery", "solar wings (1 of 2)", "body panels"],
    "OBDH": ["OBC A/B"],
    "TT&C": ["S-band transponder P/R", "S-band patch release"],
    "AOCS": ["reaction wheels (3 of 4)", "star cameras (1 of 2)", "magnetometer", "magnetorquers (3)",
             "gyro unit", "CSS assembly"],
    "Payload": ["payload imager"],
}


def report() -> dict:
    r: dict = {}
    R1 = ch03.system_r(t=HPY)[0]
    R3, rows = ch03.system_r()
    wR1 = math.exp(-((365.25 / 200.25) ** 0.54))
    r["4A"] = {"R1_pred": R1, "R3_pred": R3, "R1_weibull": wR1, "R1_KM": 0.34, "launch_success": 0.646,
               "R1_weibull_incl_launch": 0.646 * wR1, "R1_KM_incl_launch": 0.646 * 0.34,
               "ratio_unrel_KM_vs_pred": (1 - 0.34) / (1 - R1)}
    # 4B
    out = {}
    for lab, x, n in (("2000-2008", 40, 139), ("2000-2008 (n=140)", 40, 140), ("2009-2016", 163, 383),
                      ("2009-2016 (Table 3)", 160, 383)):
        out[lab] = {"x": x, "n": n, "p": x / n, "wilson": wilson(x, n), "cp": clopper(x, n)}
    x1, n1, x2, n2 = 40, 139, 163, 383
    p = (x1 + x2) / (n1 + n2)
    z = (x2 / n2 - x1 / n1) / math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    pz = 2 * (1 - stats.norm.cdf(abs(z)))
    _, pf = stats.fisher_exact([[x1, n1 - x1], [x2, n2 - x2]])
    out["test"] = {"pooled": p, "z": z, "p_two_sided": pz, "p_fisher": float(pf), "diff": x2 / n2 - x1 / n1}
    # sensitivity: period total from the report's Table 3 (160 of 383) instead of the quoted 42.6 %
    x3 = 160
    p3 = (x1 + x3) / (n1 + n2)
    z3 = (x3 / n2 - x1 / n1) / math.sqrt(p3 * (1 - p3) * (1 / n1 + 1 / n2))
    out["test_table3"] = {"z": z3, "p_two_sided": 2 * (1 - stats.norm.cdf(abs(z3)))}
    out["partial_as_success_2009_2016"] = {"p": 0.382, "x": round(0.382 * 383), "wilson": wilson(round(0.382 * 383), 383)}
    r["4B"] = out
    # 4C allocation
    rmap = dict(rows)
    target = 0.80
    pred = {s: math.prod(rmap[b] for b in bl) for s, bl in SUBSYS.items()}
    eq = target ** (1 / len(SUBSYS))
    lam_eq = {s: -math.log(v) / T for s, v in pred.items()}
    tot = sum(lam_eq.values())
    arinc = {s: target ** (l / tot) for s, l in lam_eq.items()}
    r["4C"] = {"target": target, "pred": pred, "equal": eq, "arinc": arinc,
               "weights": {s: l / tot for s, l in lam_eq.items()},
               "prod_pred": math.prod(pred.values()), "prod_arinc": math.prod(arinc.values()),
               "equal_meets": {s: pred[s] >= eq for s in pred}, "arinc_margin": {s: pred[s] - arinc[s] for s in pred}}
    # 4D Tier-2 heritage chain (rates per 1e6 h copied from the SpaceCDF agent module)
    tier2 = {"eps": 2.5, "aocs": 3.0, "ttc": 1.5, "obdh": 2.0, "tcs": 0.5, "propulsion": 4.0,
             "structure": 0.1, "payload": 3.0}
    lt = sum(tier2.values()) * 1e-6
    lt_np = (sum(tier2.values()) - tier2["propulsion"]) * 1e-6
    r["4D"] = {"sum_per_1e6h": sum(tier2.values()), "R3_all": math.exp(-lt * T), "R3_no_prop": math.exp(-lt_np * T),
               "MTBF_h": 1 / lt, "R1_all": math.exp(-lt * HPY)}
    # 4E Arrhenius adjustment
    Tref = 25.0
    temps = {"nominal_low": 10.0, "nominal_high": 20.0, "yellow_high": 60.0, "red_high": 70.0}
    af = {}
    for ea in (0.3, 0.5, 0.7):
        af[ea] = {k: math.exp(ea / K_B * (1 / (Tref + 273.15) - 1 / (t + 273.15))) for k, t in temps.items()}
    # EOSAT-1 R(3 y) if all avionics boards (EPS control, PDM, OBC, transponder) ran at 60 C, Ea 0.5 eV
    hot = []
    f60 = af[0.5]["yellow_high"]
    for n, ty, a, pp in ch03.BLOCKS:
        if n in ("EPS control/MPPT", "PDM A/B", "OBC A/B", "S-band transponder P/R"):
            fit, _ = ch03.params(ty, pp)
            pp = dict(pp); pp["fit"] = fit * f60
        hot.append((n, ty, a, pp))
    r["4E"] = {"Tref_C": Tref, "temps": temps, "AF": af, "R3_avionics_60C_Ea05": ch03.system_r(blocks=hot)[0],
               "PDM_fit_planning": ch03.FIT["eps"] / 2, "PDM_fit_60C_Ea05": ch03.FIT["eps"] / 2 * f60,
               "PDM_fit_15C_Ea05": ch03.FIT["eps"] / 2 * math.exp(0.5 / K_B * (1 / 298.15 - 1 / 288.15))}
    # 4F gamma-Poisson update
    lam0 = 2000e-9; a0 = 2.0; b0 = a0 / lam0
    k, t_unit = 1, 40 * HPY
    a1, b1 = a0 + k, b0 + t_unit
    lam1 = a1 / b1
    up90 = stats.gamma.ppf(0.9, a1, scale=1 / b1)
    up90_0 = stats.gamma.ppf(0.9, a0, scale=1 / b0)
    r["4F"] = {"prior_mean_fit": lam0 * 1e9, "a0": a0, "b0_h": b0, "unit_hours": t_unit, "failures": k,
               "post_mean_fit": lam1 * 1e9, "post_90_fit": up90 * 1e9, "prior_90_fit": up90_0 * 1e9,
               "mle_fit": k / t_unit * 1e9}
    # 4H derived quantities quoted in the text
    ea_over_k = 0.5 / K_B
    dinv = 1 / 298.15 - 1 / 333.15
    lam_r365 = -math.log(0.34) / 365.0
    hot_r = {}
    for ea in (0.3, 0.7):
        fac = af[ea]["yellow_high"]; bl = []
        for n, ty, a, pp in ch03.BLOCKS:
            if n in ("EPS control/MPPT", "PDM A/B", "OBC A/B", "S-band transponder P/R"):
                fit, _ = ch03.params(ty, pp); pp = dict(pp); pp["fit"] = fit * fac
            bl.append((n, ty, a, pp))
        hot_r[ea] = ch03.system_r(blocks=bl)[0]
    b10 = 10 / lam0
    r["4H"] = {"Ea_over_kB_K": ea_over_k, "dinv": dinv, "exponent": ea_over_k * dinv,
               "AF_hand": math.exp(ea_over_k * dinv), "median_exp_matched_R365_d": math.log(2) / lam_r365,
               "R3_avionics_60C_Ea03": hot_r[0.3], "R3_avionics_60C_Ea07": hot_r[0.7],
               "post_mean_shape10_fit": 11 / (b10 + t_unit) * 1e9,
               "diff_rbd_tier2": R3 - r["4D"]["R3_all"], "diff_rbd_tier2_noprop": R3 - r["4D"]["R3_no_prop"],
               "equal_shortfall": {s_: r["4C"]["equal"] - v for s_, v in r["4C"]["pred"].items() if v < r["4C"]["equal"]}}
    # 4G success run
    r["4G"] = {"R_lower_13_of_13_C090": 0.10 ** (1 / 13), "R_lower_13_of_13_C060": 0.40 ** (1 / 13)}
    return r


def main():
    r = report()
    if "--json" in sys.argv:
        print(json.dumps(r, indent=1, default=str)); return
    a = r["4A"]
    print(f"4A predicted R(1 y) {a['R1_pred']:.3f}, R(3 y) {a['R3_pred']:.3f}; Weibull R(1 y) {a['R1_weibull']:.3f};"
          f" KM {a['R1_KM']}; with launch success 0.646: Weibull {a['R1_weibull_incl_launch']:.3f}, KM "
          f"{a['R1_KM_incl_launch']:.3f}; unreliability ratio KM/pred {a['ratio_unrel_KM_vs_pred']:.1f}")
    b = r["4B"]
    for k in ("2000-2008", "2000-2008 (n=140)", "2009-2016", "2009-2016 (Table 3)"):
        v = b[k]
        print(f"4B {k}: {v['x']}/{v['n']} = {v['p']:.4f}; Wilson [{v['wilson'][0]:.3f}, {v['wilson'][1]:.3f}];"
              f" CP [{v['cp'][0]:.3f}, {v['cp'][1]:.3f}]")
    t = b["test"]
    print(f"   rise {t['diff']:.3f}; pooled {t['pooled']:.3f}; z {t['z']:.2f}; p {t['p_two_sided']:.4f}; Fisher p {t['p_fisher']:.4f}")
    print(f"   with Table 3 count 160/383: z {b['test_table3']['z']:.2f}; p {b['test_table3']['p_two_sided']:.4f}")
    ps = b["partial_as_success_2009_2016"]
    print(f"   partial as success: {ps['x']}/383, Wilson [{ps['wilson'][0]:.3f}, {ps['wilson'][1]:.3f}]")
    c = r["4C"]
    print(f"4C equal apportionment R_i = {c['equal']:.4f}")
    for s in c["pred"]:
        print(f"   {s:32s} pred {c['pred'][s]:.4f}  weight {c['weights'][s]:.3f}  ARINC {c['arinc'][s]:.4f}  "
              f"margin {c['arinc_margin'][s]:+.4f}  meets equal: {c['equal_meets'][s]}")
    print(f"   product pred {c['prod_pred']:.4f}; product ARINC {c['prod_arinc']:.4f}")
    d = r["4D"]
    print(f"4D Tier-2 chain sum {d['sum_per_1e6h']} /1e6 h; R3 {d['R3_all']:.3f}; without propulsion {d['R3_no_prop']:.3f};"
          f" R1 {d['R1_all']:.3f}; MTBF {d['MTBF_h']:.0f} h")
    e = r["4E"]
    for ea, v in e["AF"].items():
        print(f"4E Ea {ea} eV: " + ", ".join(f"{k} {x:.3f}" for k, x in v.items()))
    print(f"   PDM path {e['PDM_fit_planning']:.0f} FIT -> 60 C {e['PDM_fit_60C_Ea05']:.0f} FIT, 15 C "
          f"{e['PDM_fit_15C_Ea05']:.0f} FIT (Ea 0.5); R(3 y) avionics at 60 C {e['R3_avionics_60C_Ea05']:.4f}")
    f = r["4F"]
    print(f"4F prior {f['prior_mean_fit']:.0f} FIT (a0 {f['a0']}, b0 {f['b0_h']:.0f} h), {f['failures']} failure in "
          f"{f['unit_hours']:.0f} h: posterior mean {f['post_mean_fit']:.0f} FIT, 90 % upper {f['post_90_fit']:.0f} FIT"
          f" (prior 90 % {f['prior_90_fit']:.0f}); MLE {f['mle_fit']:.0f} FIT")
    h = r["4H"]
    print(f"4H Ea/kB {h['Ea_over_kB_K']:.0f} K; dinv {h['dinv']:.4e}; exponent {h['exponent']:.3f}; AF {h['AF_hand']:.2f};"
          f" exp median matched to R365=0.34: {h['median_exp_matched_R365_d']:.0f} d; R3 avionics 60 C Ea 0.3 "
          f"{h['R3_avionics_60C_Ea03']:.4f}, Ea 0.7 {h['R3_avionics_60C_Ea07']:.4f}; posterior shape 10 "
          f"{h['post_mean_shape10_fit']:.0f} FIT; RBD - tier2 {h['diff_rbd_tier2']:.3f} (no prop {h['diff_rbd_tier2_noprop']:.3f});"
          f" equal shortfalls {h['equal_shortfall']}")
    g = r["4G"]
    print(f"4G 13 of 13: R_lower 90 % {g['R_lower_13_of_13_C090']:.3f}; 60 % {g['R_lower_13_of_13_C060']:.3f}")


if __name__ == "__main__":
    main()
