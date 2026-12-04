#!/usr/bin/env python3
"""Appendix D -- numerical checks of every derivation in the appendix.

Each derivation's closed form is compared with an independent numerical route. Values for the
spacecraft come from 00_baseline_check.json (NUMBERS H-series) so the appendix and Chapters 3, 10
and 11 use the same inputs. Writes ch94_derivations.json.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import quad, solve_ivp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch03_test_levels as tl          # noqa: E402

G0 = 9.80665
SIGMA = 5.670374419e-8
MU0 = 4e-7 * math.pi
MU = 3.986004418e14


def main():
    base = json.loads((HERE / "00_baseline_check.json").read_text(encoding="utf-8"))
    out = {}
    # D.1 PSD integration on log-log segments
    cf = tl.grms(tl.GEVS_WM)
    num = tl.grms_fn(lambda f: tl.asd_at(tl.GEVS_WM, f))
    seg = []
    for (f1, p1), (f2, p2) in zip(tl.GEVS_WM[:-1], tl.GEVS_WM[1:]):
        n = math.log(p2 / p1) / math.log(f2 / f1)
        seg.append({"f1": f1, "f2": f2, "n": n, "db_per_oct": 10 * math.log10(2) * n,
                    "g2": p1 * f1 / (n + 1) * ((f2 / f1) ** (n + 1) - 1) if abs(n + 1) > 1e-12 else p1 * f1 * math.log(f2 / f1)})
    out["D1"] = {"closed_form_grms": cf, "numerical_grms": num, "segments": seg,
                 "special_case_n_minus1_example_g2": 0.04 * 500 * math.log(2000 / 500)}
    # D.2 +3 dB
    out["D2"] = {"psd_ratio_3db": 10 ** 0.3, "grms_ratio_3db": 10 ** 0.15, "sqrt2": math.sqrt(2),
                 "grms_ratio_exact_2x": math.sqrt(2.0)}
    # D.3 Miles' equation vs numerical integration of the SDOF absolute transmissibility
    fn, Q, W = 150.0, 10.0, 0.04
    zeta = 1 / (2 * Q)
    miles = math.sqrt(math.pi / 2 * fn * Q * W)

    def h2(f):
        r = f / fn
        return (1 + (2 * zeta * r) ** 2) / ((1 - r * r) ** 2 + (2 * zeta * r) ** 2)
    num_resp = math.sqrt(quad(lambda f: h2(f) * W, 20, 2000, points=[fn], limit=400)[0])
    num_resp_inf = math.sqrt(quad(lambda f: h2(f) * W, 0, 200 * fn, points=[0.9 * fn, fn, 1.1 * fn], limit=4000)[0])
    rel_disp_rms = math.sqrt(quad(lambda f: W * G0 ** 2 / (2 * math.pi * fn) ** 4 /
                                  ((1 - (f / fn) ** 2) ** 2 + (2 * zeta * f / fn) ** 2), 0, 20 * fn, points=[0.9 * fn, fn, 1.1 * fn], limit=2000)[0])
    out["D3"] = {"fn_hz": fn, "Q": Q, "W_g2_hz": W, "miles_grms": miles, "numerical_20_2000_grms": num_resp,
                 "numerical_0_inf_grms": num_resp_inf, "ratio_num_inf_over_miles": num_resp_inf / miles,
                 "three_sigma_g": 3 * miles, "rel_disp_rms_mm": rel_disp_rms * 1e3,
                 "rel_disp_from_miles_mm": miles * G0 / (2 * math.pi * fn) ** 2 * 1e3}
    # D.4 sine displacement and crossover
    a = 1.25 * 1.5
    d5 = a * G0 / (2 * math.pi * 5) ** 2
    v5 = a * G0 / (2 * math.pi * 5)
    out["D4"] = {"a_g": a, "d_at_5hz_mm": d5 * 1e3, "via_velocity_mm": v5 / (2 * math.pi * 5) * 1e3,
                 "f_cross_12p7mm_hz": math.sqrt(a * G0 / 12.7e-3) / (2 * math.pi),
                 "check_d_at_fc_mm": a * G0 / (2 * math.pi * (math.sqrt(a * G0 / 12.7e-3) / (2 * math.pi))) ** 2 * 1e3}
    # D.5 radiative time constant and settling
    C = base["H4.spacecraft_heat_capacity_J_per_K"]["value"]
    A = base["H4.external_area_m2_stowed"]["value"]
    eps = base["H4.mean_ir_emissivity"]["value"]
    T0, Tp = 293.15, 303.15
    tau = C / (4 * SIGMA * eps * A * T0 ** 3)
    sol = solve_ivp(lambda t, T: [-eps * A * SIGMA * (T[0] ** 4 - Tp ** 4) / C], (0, 20 * 3600), [T0],
                    events=lambda t, T: T[0] - (Tp - 1.0), rtol=1e-9, atol=1e-9, max_step=60)
    t_set = sol.t_events[0][0] / 3600
    tau_m = C / (4 * SIGMA * eps * A * ((T0 + Tp) / 2) ** 3)
    out["D5"] = {"C_J_K": C, "A_m2": A, "eps": eps, "tau_h": tau / 3600, "settle_1K_of_10K_h": t_set,
                 "linear_tau_ln10_h": tau_m * math.log(10) / 3600,
                 "baseline_tau_h": base["H4.radiative_time_constant_h"]["value"],
                 "baseline_settle_h": base["H4.time_to_within_1K_of_10K_step_h"]["value"]}
    # D.6 dipole field and torque
    m = math.sqrt(0.008 ** 2 + 0.005 ** 2 + 0.006 ** 2)
    r = 1.0
    b_axis = MU0 * m / (2 * math.pi * r ** 3)
    # numerical: B = -mu0 grad(phi), phi = m cos(th) / (4 pi r^2), on the axis by finite difference
    phi = lambda z: m / (4 * math.pi * z ** 2)
    h = 1e-5
    b_num = -MU0 * (phi(r + h) - phi(r - h)) / (2 * h)
    out["D6"] = {"m_Am2": m, "B_axis_nT": b_axis * 1e9, "B_axis_numerical_nT": b_num * 1e9,
                 "B_equator_nT": b_axis / 2 * 1e9, "torque_30uT_Nm": m * 30e-6,
                 "baseline_B_nT": base["H6.dipole_field_at_1m_axial_nT"]["value"] if "H6.dipole_field_at_1m_axial_nT" in base else None}
    # D.7 Doppler rate at closest approach, overhead pass
    R, hgt = 6371e3, 513e3
    rr = R + hgt
    v = math.sqrt(MU / rr); w = v / rr
    rho = lambda t: math.sqrt(rr * rr + R * R - 2 * rr * R * math.cos(w * t))
    dt = 0.01
    rho_dd_num = (rho(dt) - 2 * rho(0) + rho(-dt)) / dt ** 2
    out["D7"] = {"v_m_s": v, "rho_dd_closed_m_s2": v * v * R / (rr * hgt), "rho_dd_numerical_m_s2": rho_dd_num,
                 "rate_2200_hz_s": 2200e6 * v * v * R / (rr * hgt) / 299792458.0}
    # D.8 zero-error demonstration
    p, cl = 1e-5, 0.95
    out["D8"] = {"poisson_bits": -math.log(1 - cl) / p, "binomial_bits": math.log(1 - cl) / math.log(1 - p)}
    # D.9 timer setting
    out["D9"] = {"set_1pct_45min_s": 2700 / (1 - 0.01), "set_1pct_30min_s": 1800 / (1 - 0.01)}
    (HERE / "ch94_derivations.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for k, v_ in out.items():
        print(k, {kk: (float(f"{vv:.6g}") if isinstance(vv, float) else vv) for kk, vv in v_.items() if kk != "segments"})
    for s in out["D1"]["segments"]:
        print("  seg", {kk: round(vv, 4) for kk, vv in s.items()})


if __name__ == "__main__":
    main()
