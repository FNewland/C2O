#!/usr/bin/env python3
"""D4 Appendix C -- validation cases for the dependability calculations used in the book
(the specification of the planned C2O `dependability` tool, T13 in tools/TOOL_MAP.md, which is
not yet built). Each case has inputs, an expected value from an independent source (closed form,
published benchmark or second implementation), the value the volume's scripts produce, a
tolerance and a pass/fail flag. Upstream scripts are run as separate programs with --json.
Run:  python3 analysis/chC_validation.py [--json]
"""
from __future__ import annotations
import json, math, subprocess, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
def run(script):
    out = subprocess.run([sys.executable, str(HERE / script), "--json"], capture_output=True, text=True, check=True).stdout
    return json.loads(out)

base = run("00_baseline_check.py"); fta = run("ch06_fta.py"); lt = run("ch07_life_test.py")
har = run("ch13_harness.py"); sw = run("ch14_sw_audit.py")
cases = []
def case(cid, what, expected, got, tol, source):
    ok = abs(expected - got) <= tol
    cases.append(dict(id=cid, what=what, expected=expected, got=got, tol=tol, ok=ok, source=source))

# RBD
r = 0.98
case("C-RBD-1", "3 wheels in series, R = 0.98", 0.941, round(r**3, 3), 0.0005, "D1 §15.4.6 (CC BY 4.0)")
k34 = sum(math.comb(4, i) * r**i * (1 - r) ** (4 - i) for i in (3, 4))
case("C-RBD-2", "3-of-4 wheels, R = 0.98", 0.9977, round(k34, 4), 0.00005, "D1 §15.4.6 (CC BY 4.0)")
lt_ = 1500e-9 * 26298
case("C-RBD-3", "cold pair, d -> 0 limit: e^{-lt}(1+lt)", math.exp(-lt_) * (1 + lt_), base["H2"]["limit_d0"], 1e-12, "closed form")
case("C-RBD-4", "cold pair, d = 1 equals hot parallel", base["H2"]["hot_parallel"], base["H2"]["limit_d1"], 1e-12, "closed form identity")
case("C-RBD-5", "cold pair d = 0.1, closed form vs Monte Carlo (4 sigma)", base["H2"]["R_cold"], base["H2"]["R_cold_MC"], 4 * base["H2"]["MC_1sigma"], "second method")
case("C-RBD-6", "EOSAT-1 18-block RBD, closed form vs Monte Carlo (4 sigma)", base["H1"]["R_3y_redundant"], base["H1"]["R_3y_MC"], 4 * base["H1"]["MC_1sigma"], "second method")
# FTA
st = fta["baseline"]["static"]
case("C-FTA-1", "command-link tree: exact top event vs 1 - R(RBD)", st["rbd"], st["exact"], 1e-9, "RBD-FT equivalence")
case("C-FTA-2", "rare-event approximation is an upper bound", 1.0, 1.0 if st["rare"] >= st["exact"] else 0.0, 0, "Boolean algebra")
dyn, mc = fta["baseline"]["dynamic_exact"], fta["baseline"]["mc"]
case("C-FTA-3", "dynamic (cold-spare) top event vs Monte Carlo (4 sigma)", dyn, mc[0], 4 * mc[1], "second method")
# life data
w = lt["weibull"]
case("C-LIFE-1", "Weibull MLE 90 % interval covers seeded beta 0.54", 1.0, 1.0 if w["ci90_beta"][0] <= 0.54 <= w["ci90_beta"][1] else 0.0, 0, "seeded synthetic data")
case("C-LIFE-2", "Weibull MLE 90 % interval covers seeded eta 200.25 d", 1.0, 1.0 if w["ci90_eta"][0] <= 200.25 <= w["ci90_eta"][1] else 0.0, 0, "seeded synthetic data")
case("C-LIFE-3", "uncensored MLE beta vs scipy.stats.weibull_min.fit", w["scipy"][0], w["uncensored_mle"][0], 1e-4, "second implementation")
case("C-LIFE-4", "success run R = 0.98, C = 0.90", 114, lt["success_run"]["n"], 0, "n = ln(0.1)/ln(0.98) = 113.97")
case("C-LIFE-5", "GSFC Weibull median vs reported Kaplan-Meier median (within 10 %)", 110.0, base["H3"]["median_days"], 11.0, "KAMINSKIY-GSFC-2015")
# derating and harness
case("C-DER-1", "EEE-INST-002 ceramic capacitor: 100 V part may see", 60.0, 100 * 0.60, 1e-9, "EEE-INST-002 factor 0.60")
case("C-DER-2", "EOSAT-1 bus 34.0 V -> minimum rating", 56.67, round(base["H5"]["V_rated_min"], 2), 0.005, "34.0/0.60")
case("C-DER-3", "24 AWG, 18-wire bundle, 150 C wire", 4.7 * 0.65 * 0.5, har["I_der_24"]["150C"], 1e-9, "MSFC-STD-3012A")
# FMECA criticality rule (ECSS-Q-ST-30-02C as applied in Chapter 5): SN from severity, CN = SN x PN,
# critical if catastrophic or CN >= 6
SN = {1: 4, 2: 3, 3: 2, 4: 1}
def critical(sev, pn): return sev == 1 or SN[sev] * pn >= 6
rows = [((1, 1), True), ((2, 2), True), ((3, 2), False), ((3, 3), True), ((4, 4), False), ((2, 1), False)]
case("C-FMECA-1", "criticality rule on six hand-scored rows", 6, sum(critical(*a) == b for a, b in rows), 0, "hand computation")
# software checks
case("C-SW-1", "FDIR table: field and threshold_ref discrepancies", 0, len(sw["fdir_problems"]) + sum(1 for x in sw["threshold_refs"] if not x[3]), 0, "engine start-up check")
case("C-SW-2", "CRC-16 undetected random-error probability", 1 / 65536, sw["p_crc16"], 1e-15, "definition")

n_pass = sum(c["ok"] for c in cases)
out = dict(cases=cases, n=len(cases), n_pass=n_pass)

def main():
    if "--json" in sys.argv:
        print(json.dumps(out, indent=1, default=float)); return
    for c in cases:
        print(f"{c['id']:10s} {'PASS' if c['ok'] else 'FAIL'}  expected {c['expected']:.6g}  got {c['got']:.6g}  tol {c['tol']:.2g}  {c['what']}  [{c['source']}]")
    print(f"{n_pass} of {len(cases)} pass")


if __name__ == "__main__":
    main()
