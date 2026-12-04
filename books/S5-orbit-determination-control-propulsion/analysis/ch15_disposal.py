#!/usr/bin/env python3
"""S5 Ch 15 -- EOSAT-1 propulsive disposal.

D1  Disposal dv 513 -> 390 km perigee (vis-viva, prop.yaml convention r = R_E + h), six
    equal burns, and the small-burn check dv ~ v dr /(4a).
D2  Residual lifetime of 513 x hp orbits by orbit-averaged Gauss equations for a and e:
    (a) configuration method: exponential (CIRA-72-based) density, mean and 0.35 x mean;
    (b) NRLMSIS 2.1 global mean (spacecdf-common table) at constant F10.7 = 70, 140;
    (c) NRLMSIS 2.1 with the NOAA cycle-25 prediction + nominal and weak cycle 26 from the
        end of the active phase (2026-08-20 + 2 yr).
    Check: hp = 513 reproduces the circular-orbit lifetime of ch05 (L1).
D3  Perigee needed for 5 years in each scenario and its dv (bisection).
D4  Partial disposal: perigee and residual lifetime after k of 6 burns.
D5  Disposal success probability: required per-burn success for P >= 0.90 given platform
    reliability; and P for an assumed per-burn value.
D6  Pressurant energy left after depletion (no vent) and the ECSS pressure-vessel thresholds.
D7  Natural lifetime with the geometry-based B (S5-DR-31) from ch05, for the comparison.

Run: python3 -I ch15_disposal.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch09_common as C  # noqa: E402
import ch05_lifetime as L  # noqa: E402
scd = L.scd

T_EOM = 2026.633812457221 + 2.0   # end of the 2-year active phase (orbit.yaml epoch + 2 yr)
STOP = 120.0


def dv_perigee(hp_km, h1_km=513.0):
    r1 = C.RE + h1_km * 1e3
    rp = C.RE + hp_km * 1e3
    return math.sqrt(C.MU / r1) - math.sqrt(C.MU * (2 / r1 - 2 / (r1 + rp)))


def life_ecc(hp_km, ha_km, B, rho_fn, t0=0.0, max_years=60.0):
    """rho_fn(h_km, year) -> kg/m^3. Orbit-averaged a, e decay to STOP km perigee."""
    rp, ra = C.RE + hp_km * 1e3, C.RE + ha_km * 1e3
    a, e = 0.5 * (rp + ra), (ra - rp) / (ra + rp)
    t = 0.0
    while True:
        hp = (a * (1 - e) - C.RE) / 1e3
        if hp <= STOP:
            return t
        yr = t0 + t
        dadt, dedt = L.gauss_avg_rates(a, e, B, lambda h: rho_fn(h, yr), n_pts=90)
        dt = min(2 * 86400.0, 400.0 / abs(dadt))
        a += dadt * dt
        e = max(0.0, e + dedt * dt)
        t += dt / 3.15576e7
        if t > max_years:
            return max_years


def msis_const(f):
    return lambda h, yr: scd.density_kg_m3(h, f)


def msis_cycle(scen):
    return lambda h, yr: scd.density_kg_m3(h, scd.f107_at(yr, scen))


SCEN = {
    "exp_mean": (lambda h, yr: L.rho_exp(h, 1.0), 0.0),
    "exp_min": (lambda h, yr: L.rho_exp(h, L.MIN_SCALE), 0.0),
    "msis_F140": (msis_const(140.0), 0.0),
    "msis_F70": (msis_const(70.0), 0.0),
    "msis_cycle_nominal": (msis_cycle("nominal"), T_EOM),
    "msis_cycle_weak": (msis_cycle("weak"), T_EOM),
}


def main():
    out = {}
    dv = dv_perigee(390.0)
    r1 = C.RE + 513e3
    a = r1
    out["D1"] = {"dv": dv, "per_burn": dv / 6, "small_burn": math.sqrt(C.MU / r1) * 123e3 / (4 * a),
                 "f107_at_EOM_nominal": scd.f107_at(T_EOM, "nominal"), "T_EOM": T_EOM,
                 "dv_direct_reentry_hp50": dv_perigee(50.0)}
    B = L.B_CFG
    d2 = {}
    for k, (fn, t0) in SCEN.items():
        d2[k] = {"life_513x390": life_ecc(390.0, 513.0, B, fn, t0),
                 "life_513_circ": life_ecc(513.0, 513.0, B, fn, t0)}
    out["D2"] = d2
    # D3 perigee for 5 years
    d3 = {}
    for k, (fn, t0) in SCEN.items():
        lo, hi = 200.0, 513.0
        if life_ecc(513.0, 513.0, B, fn, t0) <= 5.0:
            d3[k] = {"hp_km": 513.0, "dv": 0.0}
            continue
        for _ in range(22):
            mid = 0.5 * (lo + hi)
            lt = life_ecc(mid, 513.0, B, fn, t0)
            lo, hi = (mid, hi) if lt <= 5.0 else (lo, mid)
        hp = lo
        d3[k] = {"hp_km": hp, "dv": dv_perigee(hp)}
    out["D3"] = d3
    # D4 partial disposal: k burns of dv/6 each
    v1 = math.sqrt(C.MU / r1)
    d4 = []
    for k in range(0, 7):
        dvk = k * dv / 6
        va = v1 - dvk
        a_new = 1 / (2 / r1 - va * va / C.MU)
        rp = 2 * a_new - r1
        hp = (rp - C.RE) / 1e3
        d4.append({"k": k, "hp_km": hp,
                   "life_exp_min": life_ecc(hp, 513.0, B, SCEN["exp_min"][0]),
                   "life_exp_mean": life_ecc(hp, 513.0, B, SCEN["exp_mean"][0]),
                   "life_cycle_nominal": life_ecc(hp, 513.0, B, SCEN["msis_cycle_nominal"][0], T_EOM)})
    out["D4"] = d4
    # D5 reliability
    d5 = {}
    for Rp in (1.0, 0.98, 0.95, 0.92):
        d5[f"Rp_{Rp}"] = {"p_burn_min": (0.90 / Rp) ** (1 / 6)}
    pb = 0.995   # [ASSUMPTION]
    d5["P_with_pb0995_Rp095"] = 0.95 * pb ** 6
    # with partial credit: success if at least 4 burns (if 4 burns already compliant in a scenario)
    out["D5"] = d5
    # D6 pressurant energy, thresholds
    p = C.prop_cfg()
    E = p["tank_pressure_eol_bar"] * 1e5 * p["tank_volume_cm3"] * 1e-6 / 0.4
    out["D6"] = {"E_gas_after_depletion_J": E, "ecss_pv_energy_J": 19310.0,
                 "ecss_pv_pressure_MPa": 0.69, "p_after_depletion_MPa": p["tank_pressure_eol_bar"] / 10}
    # D7 from ch05
    j = json.loads((HERE.parent / "ch05_lifetime_out.json").read_text())
    out["D7"] = {k: j[k] for k in ("L5_exp_mean_513_Bgeo_yr", "L5_exp_min_513_Bgeo_yr",
                                     "L5_msis_cycle_nominal_513_Bgeo_yr", "L5_msis_F70_513_Bgeo_yr",
                                     "L1_exp_mean_513_yr", "L1_exp_min_513_yr", "L3_msis_F70_513_yr")}
    C.dump("ch15_disposal", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
