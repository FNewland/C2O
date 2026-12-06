#!/usr/bin/env python3
"""Chapter 15 -- Worked Example 15.2 (extend or dispose?), the three-year design-life budget
check, and the timeline data for Figure 15.2.

Inputs: 00_baseline_check integrator and constants (CIRA-72 exponential, B = 77.9 kg/m2,
x0.35 solar minimum, x1.136 design case); prop.yaml dV budget lines (drag make-up 7.6 m/s/yr
design case, other active-phase lines 6.1 m/s, disposal 34.3 m/s, margins 5 % and 10 %);
reserve policy 38 m/s; X-6 disposal probability 0.92 at the end of a 2-yr active phase.
Scenario [ASSUMPTION]: 41 m/s remain at the end of year 2 and one more year is requested.
Writes ch15_extend_or_dispose.json.
"""
import json
import math
from pathlib import Path

from scipy.optimize import brentq
from _l2base import base

HERE = Path(__file__).resolve().parent
RE, MU, YEAR = base.RE, base.MU, base.YEAR
B, H0, HP = 77.9, 513e3, 390e3
DV_REM, RESERVE = 41.0, 38.0
P2 = 0.92                       # X-6 at 2 yr
A = 0.07


def dv_perigee(h_circ, hp):
    r1, rp = RE + h_circ, RE + hp
    return math.sqrt(MU / r1) - math.sqrt(MU * (2 / r1 - 2 / (r1 + rp)))


def hp_for_dv(h_circ, dv):
    return brentq(lambda hp: dv_perigee(h_circ, hp) - dv, 100e3, h_circ - 1.0)


def life(ha, hp, scale):
    return base.lifetime_eccentric(ha, hp, B, scale)


def alt_after(h0, years, scale):
    """Altitude after `years` of circular decay (no make-up)."""
    from scipy.integrate import solve_ivp

    def f(t, y):
        return [-float(base.rho(y[0] - RE, scale)) * math.sqrt(MU * y[0]) / B]
    sol = solve_ivp(f, (0, years * YEAR), [RE + h0], rtol=1e-9, atol=0.1, max_step=86400.0)
    return sol.y[0][-1] - RE


UNITS_2YR = [0.960, 0.980, 0.990, 0.995, 0.995, 0.998]   # Chapter 6 WE 6.5 [ASSUMPTION, D4]


def p_disposal(t_yr):
    """Chapter 6 series model: each unit exponential, calibrated at 2 yr; P(t) = P(2)^(t/2)."""
    return math.prod(r ** (t_yr / 2.0) for r in UNITS_2YR)


def main():
    v = math.sqrt(MU / (RE + H0))
    rho_d = float(base.rho(H0, base.DESIGN))
    dmu_design = rho_d * v * v / (2 * B) * YEAR           # 7.56 m/s/yr (H5)
    dmu = {"design": dmu_design, "mean": dmu_design / base.DESIGN,
           "solmin": dmu_design * base.SOLMIN / base.DESIGN}
    out = {"inputs": {"dv_remaining_m_s": DV_REM, "reserve_m_s": RESERVE, "P_disposal_2yr": P2,
                      "dragmakeup_m_s_per_yr": {k: round(x, 2) for k, x in dmu.items()}}}

    # ---- Option D: dispose now
    dv_d = dv_perigee(H0, HP)
    hp_all = hp_for_dv(H0, DV_REM)
    D = {"dv_m_s": round(dv_d, 2), "left_after_planned_m_s": round(DV_REM - dv_d, 2),
         "residual_mean_yr": round(life(H0, HP, 1.0), 2),
         "residual_solmin_yr": round(life(H0, HP, base.SOLMIN), 2),
         "perigee_if_all_41_used_km": round(hp_all / 1e3, 1),
         "residual_solmin_all_41_yr": round(life(H0, hp_all, base.SOLMIN), 2),
         "residual_mean_all_41_yr": round(life(H0, hp_all, 1.0), 2),
         "P_disposal": P2}
    out["option_D"] = D

    # ---- Option E1: extend one year with drag make-up
    E1 = {}
    for case in ("design", "mean"):
        left = DV_REM - dmu[case]
        hp = hp_for_dv(H0, left)
        E1[case] = {"dv_left_m_s": round(left, 2), "below_reserve": left < RESERVE,
                    "below_disposal_dv": left < dv_d,
                    "perigee_reachable_km": round(hp / 1e3, 1),
                    "residual_solmin_yr": round(life(H0, hp, base.SOLMIN), 2),
                    "residual_mean_yr": round(life(H0, hp, 1.0), 2)}
    E1["P_disposal_3yr"] = round(p_disposal(3.0), 3)
    out["option_E1_makeup"] = E1

    # ---- Option E2: extend one year without make-up (orbit decays), then dispose
    E2 = {}
    for case, sc in (("design", base.DESIGN), ("mean", 1.0), ("solmin", base.SOLMIN)):
        h1 = alt_after(H0, 1.0, sc)
        dv_same = dv_perigee(h1, HP)
        # perigee giving the same 4.17-yr solar-minimum residual life as the baseline
        target = life(H0, HP, base.SOLMIN)
        hp_t = brentq(lambda hp: life(h1, hp, base.SOLMIN) - target, 300e3, h1 - 2e3)
        dv_t = dv_perigee(h1, hp_t)
        hp_all = hp_for_dv(h1, DV_REM)
        E2[case] = {"altitude_after_1yr_km": round(h1 / 1e3, 1),
                    "decay_km": round((H0 - h1) / 1e3, 1),
                    "dv_to_390_m_s": round(dv_same, 2),
                    "residual_solmin_390_yr": round(life(h1, HP, base.SOLMIN), 2),
                    "perigee_same_4p17yr_km": round(hp_t / 1e3, 1),
                    "dv_same_4p17yr_m_s": round(dv_t, 2),
                    "perigee_all_41_km": round(hp_all / 1e3, 1),
                    "residual_solmin_all_41_yr": round(life(h1, hp_all, base.SOLMIN), 2)}
    E2["P_disposal_3yr"] = round(p_disposal(3.0), 3)
    out["option_E2_no_makeup"] = E2

    # ---- Option E3: extend half a year without make-up (P stays >= 0.90?)
    h_half = alt_after(H0, 0.5, base.DESIGN)
    t90 = 2.0 * math.log(0.90) / math.log(math.prod(UNITS_2YR))
    out["option_E3_half_year"] = {
        "altitude_after_0p5yr_design_km": round(h_half / 1e3, 1),
        "dv_to_390_m_s": round(dv_perigee(h_half, HP), 2),
        "left_after_m_s": round(DV_REM - dv_perigee(h_half, HP), 2),
        "residual_solmin_390_yr": round(life(h_half, HP, base.SOLMIN), 2),
        "P_disposal_2p5yr": round(p_disposal(2.5), 3),
        "t_at_P0p90_yr": round(t90, 2)}

    # ---- Footprint (area-time product, expected with P_disposal), solar-minimum case
    nat_min = base.lifetime_circular(H0, B, base.SOLMIN)
    nat_mean = base.lifetime_circular(H0, B, 1.0)

    def eatp(P, t_act, res, nat):
        return A * (t_act + P * res + (1 - P) * nat)
    fp = {
        "D_solmin": eatp(P2, 2, life(H0, HP, base.SOLMIN), nat_min),
        "D_mean": eatp(P2, 2, life(H0, HP, 1.0), nat_mean),
        "E1_design_solmin": eatp(p_disposal(3), 3, E1["design"]["residual_solmin_yr"], nat_min),
        "E2_design_solmin": eatp(p_disposal(3), 3, E2["design"]["residual_solmin_390_yr"],
                                 base.lifetime_circular(E2["design"]["altitude_after_1yr_km"] * 1e3,
                                                        B, base.SOLMIN)),
    }
    out["expected_atp_m2yr"] = {k: round(x, 3) for k, x in fp.items()}

    # ---- Three-year design life: dV budget at the design case (prop.yaml structure, iodine
    # baseline: deterministic 56.93 m/s for two years, of which 15.11 m/s drag make-up)
    import sys as _s
    _s.path.insert(0, str(HERE))
    from _prop_baselines import SUBTOTAL_2YR_DV, MISSION_STARTS, QUAL_CYCLES, live
    other = SUBTOTAL_2YR_DV - 15.11
    def required(years):
        det = (15.11 / 2.0) * years + other
        return det * 1.05 * 1.10, det
    req2, det2 = required(2.0)
    req3, det3 = required(3.0)
    Lp = live(base.load("subsystems/prop.yaml"))
    cap = round(Lp["capability"], 1)
    extra_arcs = (req3 - req2) / Lp["dv_arc"]
    out["design_life_check"] = {
        "required_2yr_m_s": round(req2, 2), "check_prop_yaml_65p76": 65.76,
        "required_3yr_m_s": round(req3, 1), "capability_m_s": cap,
        "margin_3yr_m_s": round(cap - req3, 1),
        "third_year_arcs": round(extra_arcs, 1),
        "third_year_firing_h": round(extra_arcs * 1200 / 3600, 1),
        "starts_3yr": round(MISSION_STARTS + extra_arcs),
        "qualified_cycles_published": QUAL_CYCLES,
        "life_test_1p5x_3yr": round(1.5 * (MISSION_STARTS + extra_arcs)),
        "check_det2": round(det2, 2),
        "former": {"required_2yr_m_s": 64.1, "required_3yr_m_s": 72.8, "capability_mean_isp_m_s": 66.9,
                   "capability_blowdown_m_s": 65.8, "shortfall_3yr_m_s": 5.9,
                   "active_years_that_close_mean_isp": 2.32}}

    # ---- Figure 15.2 timeline (years from launch)
    out["fig15_2"] = {"active_end": 2.0, "res_mean": round(life(H0, HP, 1.0), 2),
                      "res_min": round(life(H0, HP, base.SOLMIN), 2),
                      "nat_mean": round(nat_mean, 2), "nat_min": round(nat_min, 2)}
    (HERE / "ch15_extend_or_dispose.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
