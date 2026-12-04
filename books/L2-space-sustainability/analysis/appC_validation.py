#!/usr/bin/env python3
"""Appendix C -- validation cases for the volume's proposed tools, run against the analysis
scripts that stand in for them in this edition.

V1  Lifetime (T1): closed form for an exponential atmosphere with constant scale height,
    t = H B / (rho0 sqrt(mu a0)) (1 - exp(-dh/H)), against the numerical integrator of
    00_baseline_check.py run on the same single-layer atmosphere.
V2  Lifetime (T1): EOSAT-1 regression values H1, H3 and the 1/k scaling with density.
V3  Footprint (T3): SSR2021 weights and factors, area-time hand checks.
Results of other chapters' validation cases are read from their output files when present.
Writes appC_validation.json.
"""
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from _l2base import base

HERE = Path(__file__).resolve().parent
MU, RE, YEAR = base.MU, base.RE, base.YEAR


def closed_form(h0, h1, H, rho0, B):
    a0 = RE + h0
    return H * B / (rho0 * math.sqrt(MU * a0)) * (1 - math.exp(-(h0 - h1) / H)) / YEAR


def numeric(h0, h1, H, rho0, B):
    def f(t, y):
        return [-rho0 * math.exp(-(y[0] - RE - h0) / H) * math.sqrt(MU * y[0]) / B]

    def hit(t, y):
        return y[0] - (RE + h1)
    hit.terminal, hit.direction = True, -1
    s = solve_ivp(f, (0, 500 * YEAR), [RE + h0], events=hit, rtol=1e-10, atol=0.01, max_step=86400 * 5)
    return s.t_events[0][0] / YEAR


def main():
    out = {}
    cases = []
    for h0, h1, H in [(513e3, 450e3, 63.822e3), (513e3, 300e3, 63.822e3), (400e3, 300e3, 58.515e3)]:
        rho0 = float(base.rho(h0))
        cf, nu = closed_form(h0, h1, H, rho0, 77.9), numeric(h0, h1, H, rho0, 77.9)
        cases.append({"h0_km": h0 / 1e3, "h_end_km": h1 / 1e3, "H_km": H / 1e3,
                      "closed_form_yr": round(cf, 4), "numeric_yr": round(nu, 4),
                      "diff_pct": round(100 * (cf - nu) / nu, 2)})
    out["V1_closed_form"] = cases
    L = {"nat_mean": base.lifetime_circular(513e3, 77.9, 1.0),
         "nat_min": base.lifetime_circular(513e3, 77.9, base.SOLMIN),
         "res_mean": base.lifetime_eccentric(513e3, 390e3, 77.9, 1.0),
         "res_min": base.lifetime_eccentric(513e3, 390e3, 77.9, base.SOLMIN)}
    out["V2_regression"] = {k: round(v, 2) for k, v in L.items()}
    out["V2_expected"] = {"nat_mean": 4.95, "nat_min": 14.15, "res_mean": 1.46, "res_min": 4.17}
    out["V2_pass"] = all(abs(out["V2_regression"][k] - v) < 0.005 for k, v in out["V2_expected"].items())
    out["V2_ratio_nat"] = round(L["nat_min"] / L["nat_mean"], 3)
    out["V2_ratio_expected_1_over_0p35"] = round(1 / 0.35, 3)
    W = [0.50, 0.15, 0.15, 0.15, 0.05]
    out["V3_weights_sum"] = round(sum(W), 6)
    out["V3_factors"] = [0.5, 0.6, 0.8, 1.0]
    out["V3_atp_hand"] = {"natural_mean": round(0.07 * (2 + 4.95), 4), "disposal_mean": round(0.07 * (2 + 1.46), 4),
                          "natural_solmin": round(0.07 * (2 + 14.15), 4), "disposal_solmin": round(0.07 * (2 + 4.17), 4)}
    # other chapters' validation outputs, if present
    for name, key in [("ch08_demise_screen.out.json", "benchmark_steel_flywheel"),
                      ("ch05_lifetime_compliance.out.json", None),
                      ("ch11_brightness.out.json", None), ("ch12_lca_screen.out.json", None)]:
        p = HERE / name
        out[f"present_{name}"] = p.exists()
        if p.exists() and key:
            d = json.loads(p.read_text())
            d = d.get("results", d)
            out[f"{name}:{key}"] = d.get(key)
    (HERE / "appC_validation.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
