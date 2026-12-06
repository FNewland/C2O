#!/usr/bin/env python3
"""L2 Chapter 6 -- design for disposal: propulsive sizing, drag-sail trade, disposal reliability.

WE 6.1  disposal delta-V 513 -> 390 km perigee (H2 reproduced), linearised check, sensitivity
WE 6.2  residual lifetime (H3 reproduced) and the inverse problem: perigee / delta-V for a
        target lifetime of 5.0 yr at solar minimum (prop.yaml quotes 405 km / 30.1 m/s)
        burn-by-burn perigee for six equal burns at one apsis (NOM-014), burn durations
WE 6.3  disposal share of the delta-V budget (H4) and the effect of a drag make-up overrun
WE 6.4  drag-sail trade: lifetime from 513 km vs sail area; area-time product
WE 6.5  probability of successful disposal: series reliability block diagram [ASSUMPTION:
        unit reliabilities at 2 yr are placeholders pending D4], one-year extension
Density: CIRA-72 table of 00_baseline_check.py, x1 (mean) and x0.35 (solar minimum).
"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch05to08_common import base, dump, show, HERE, load  # noqa: E402

MU, RE, G0 = base.MU, base.RE, base.G0
B0, H0, HP = 77.9, 513.0, 390.0
SOLMIN = base.SOLMIN


def dv_perigee(h1_km, hp_km):
    r1, rp = RE + h1_km * 1e3, RE + hp_km * 1e3
    return math.sqrt(MU / r1) - math.sqrt(MU * (2 / r1 - 2 / (r1 + rp)))


def perigee_after(h1_km, dv):
    r1 = RE + h1_km * 1e3
    v = math.sqrt(MU / r1) - dv
    a = 1.0 / (2.0 / r1 - v * v / MU)
    return (2 * a - r1 - RE) / 1e3


def life(hp_km, scale, B=B0, ha_km=H0):
    if abs(hp_km - ha_km) < 1e-6:
        return base.lifetime_circular(ha_km * 1e3, B, scale)
    return base.lifetime_eccentric(ha_km * 1e3, hp_km * 1e3, B, scale)


def main():
    prop, aocs, geom = load("subsystems/prop.yaml"), load("subsystems/aocs.yaml"), load("geometry.yaml")
    # Live iodine baseline (prop.yaml) and the former monopropellant held as constants
    # (_prop_baselines.FORMER_MONOPROP) for the blowdown worked example.
    from _prop_baselines import live, disposal_as_arcs, FORMER_MONOPROP as FM, \
        REQUIRED_2YR_DV, SUBTOTAL_2YR_DV, MISSION_STARTS, QUAL_CYCLES, ARC_PER_DAY, ARC_S
    L = live(prop)
    m_dry, m_prop = L["m_dry"], L["m_p"]
    f_dry, f_prop = FM["sc_dry_mass_kg"], FM["propellant_mass_kg"]
    isp_bol, isp_eol = FM["isp_bol_s"], FM["isp_eol_s"]
    F0 = FM["thrust_bol_n"]
    p_bol, p_eol = FM["tank_pressure_bol_bar"], FM["tank_pressure_eol_bar"]
    cd = float(aocs["disturbances"]["cd"])
    res = {}

    # ---------------- WE 6.1
    dv = dv_perigee(H0, HP)
    r1 = RE + H0 * 1e3
    v1 = math.sqrt(MU / r1)
    res["WE6_1"] = {
        "dv_m_s": round(dv, 2),
        "check_linearised_m_s": round(v1 * (H0 - HP) * 1e3 / (4 * r1), 2),
        "sensitivity_km_per_m_s": round((H0 - HP) / dv, 2),
        "local_sensitivity_at_513_km_per_m_s": round(4 * r1 / v1 / 1e3, 2),
        "v_circ_513_m_s": round(v1, 1),
    }

    # Iodine baseline: the disposal is flown as 20-min arcs centred on apogee, one per orbit.
    arcs = disposal_as_arcs(prop, dv)
    per_day = L["dv_arc"] * L["eta_apsis"] * ARC_PER_DAY          # impulsive-equivalent m/s per day
    ladder = []
    d = 0
    while True:
        dvi = min(d * per_day, dv)
        ladder.append(round(perigee_after(H0, dvi), 1))
        if dvi >= dv:
            break
        d += 5
    res["arcs"] = dict(arcs, **{
        "dv_per_arc_m_s": round(L["dv_arc"], 4), "arc_s": ARC_S,
        "arc_deg": round(2 * L["phi_deg"], 1), "eta_apsis": round(L["eta_apsis"], 3),
        "impulsive_equiv_per_day_m_s": round(per_day, 3),
        "perigee_every_5_days_km": ladder,
        "check_arcs_times_dv": round(arcs["arcs"] * L["dv_arc"] * L["eta_apsis"], 2),
        "thrust_n": L["F"], "isp_s": L["isp"],
    })

    # FORMER blowdown module (worked example kept): six equal burns at the same apsis
    nb = 6
    per = [round(perigee_after(H0, k * dv / nb), 1) for k in range(nb + 1)]
    m_before = f_dry + f_prop - FM["active_phase_use_kg"]      # former: active phase used 0.145 kg
    # burn duration: thrust scales with pressure; EOL thrust 0.33 x 9.33/22 = 0.14 N;
    # NOM-014 quotes 0.15-0.22 N over the disposal burns
    F_eol = F0 * p_eol / p_bol
    res["burns"] = {
        "basis": "former LMP-103S blowdown module (held constants)",
        "n_burns": nb, "dv_each_m_s": round(dv / nb, 2),
        "perigee_after_each_km": per,
        "check_single_impulse_perigee_km": round(perigee_after(H0, dv), 1),
        "thrust_eol_n": round(F_eol, 3),
        "burn_time_at_0p22N_s": round(m_before * dv / nb / 0.22, 0),
        "burn_time_at_0p15N_s": round(m_before * dv / nb / 0.15, 0),
        "burn_time_at_eol_thrust_s": round(m_before * dv / nb / F_eol, 0),
        "mass_before_disposal_kg": round(m_before, 3),
    }
    # finite-burn arc with the attitude held at the mid-point direction: efficiency sin(x)/x,
    # x = half the arc swept by the velocity vector during the burn
    T = 2 * math.pi * math.sqrt(r1 ** 3 / MU)
    for tb in (319.0, 480.0):
        x = math.pi * tb / T
        res["burns"][f"arc_deg_{int(tb)}s"] = round(math.degrees(2 * x), 1)
        res["burns"][f"cosine_loss_pct_{int(tb)}s"] = round(100 * (1 - math.sin(x) / x), 2)
    res["burns"]["period_min"] = round(T / 60, 1)
    tb1 = m_before * dv / F_eol                      # Problem 9: one burn at EOL thrust
    x1 = math.pi * tb1 / T
    res["burns"]["P9_single_burn_s"] = round(tb1, 0)
    res["burns"]["P9_single_burn_arc_deg"] = round(math.degrees(2 * x1), 0)
    res["burns"]["P9_single_burn_efficiency"] = round(math.sin(x1) / x1, 3)

    # ---------------- WE 6.2 residual lifetime vs perigee, inverse problem
    grid = list(range(200, 514, 10)) + [513]
    tab = []
    for hp in grid:
        tab.append({"hp_km": hp, "dv_m_s": round(dv_perigee(H0, hp), 2),
                    "life_mean_yr": round(life(hp, 1.0), 3),
                    "life_solmin_yr": round(life(hp, SOLMIN), 3)})
    res["perigee_table"] = tab
    hp5 = brentq(lambda h: life(h, SOLMIN) - 5.0, 380.0, 470.0, xtol=0.05)
    hp5_mean = brentq(lambda h: life(h, 1.0) - 5.0, 400.0, 512.9, xtol=0.05) \
        if life(512.9, 1.0) > 5.0 else None
    res["WE6_2"] = {
        "residual_mean_yr": round(life(HP, 1.0), 2),
        "residual_solmin_yr": round(life(HP, SOLMIN), 2),
        "perigee_for_5yr_solmin_km": round(hp5, 1),
        "dv_for_5yr_solmin_m_s": round(dv_perigee(H0, hp5), 2),
        "prop_yaml_quote": "405 km / 30.1 m/s",
        "margin_solmin_pct_at_390": round(100 * (5 - life(HP, SOLMIN)) / 5, 1),
        "perigee_200_dv_m_s": round(dv_perigee(H0, 200), 2),
        "perigee_200_life_mean_yr": round(life(200, 1.0), 3),
        "perigee_200_life_solmin_yr": round(life(200, SOLMIN), 3),
        "direct_reentry_perigee_50km_dv_m_s": round(dv_perigee(H0, 50), 1),
    }

    # ---------------- WE 6.3 budget share and overrun (iodine baseline)
    m_wet = m_dry + m_prop
    cap = L["capability"]
    dm_yr = 7.56  # H5, m/s per year design case
    ext = dm_yr * 1.05 * 1.10                         # one more year of drag make-up with margins
    ext_arcs = ext / L["dv_arc"]                      # tangential arcs: no apsis loss
    f_wet = f_dry + f_prop
    f_cap = 0.5 * (isp_bol + isp_eol) * G0 * math.log(f_wet / f_dry)
    res["WE6_3"] = {
        "capability_m_s": round(cap, 1),
        "required_2yr_m_s": REQUIRED_2YR_DV,
        "share_of_capability_pct": round(100 * arcs["dv_arcs_m_s"] / cap, 1),
        "share_of_required_pct": round(100 * arcs["dv_arcs_m_s"] / REQUIRED_2YR_DV, 1),
        "disposal_iodine_g_rocket": arcs["iodine_g_rocket"],
        "disposal_iodine_g_sim": arcs["iodine_g_sim"],
        "reserve_1p1_m_s": round(1.1 * arcs["dv_arcs_m_s"], 2),
        "dv_margin_capability_minus_required_m_s": round(cap - REQUIRED_2YR_DV, 1),
        "dragmakeup_2yr_design_m_s": round(2 * dm_yr, 1),
        "overrun_20pct_2yr_m_s": round(0.2 * 2 * dm_yr, 2),
        "extension_1yr_dragmakeup_m_s": round(dm_yr, 2),
        "extension_1yr_dragmakeup_plus_margins_m_s": round(ext, 2),
        "extension_1yr_arcs": round(ext_arcs, 1),
        "extension_1yr_firing_h": round(ext_arcs * ARC_S / 3600, 1),
        "mission_starts_2yr": MISSION_STARTS,
        "mission_starts_3yr": round(MISSION_STARTS + ext_arcs),
        "qualified_cycles_published": QUAL_CYCLES,
        "life_test_1p5x_2yr": round(1.5 * MISSION_STARTS),
        "life_test_1p5x_3yr": round(1.5 * (MISSION_STARTS + ext_arcs)),
        "former": {
            "capability_mean_isp_m_s": round(f_cap, 1),
            "share_of_capability_pct": round(100 * dv / f_cap, 1),
            "share_of_required_64p1_pct": round(100 * dv / 64.1, 1),
            "prop_disposal_isp196_kg": round(m_before * (1 - math.exp(-dv / (isp_eol * G0))), 3),
            "prop_disposal_isp205_kg": round(m_before * (1 - math.exp(-dv / (205 * G0))), 3),
            "reserve_1p1_m_s": round(1.1 * dv, 1),
            "budget_margin_mean_isp_m_s": 2.8, "budget_margin_blowdown_m_s": 1.7,
            "margin_after_1yr_extension_mean_isp_m_s": round(2.8 - ext, 2),
            "margin_after_1yr_extension_blowdown_m_s": round(1.7 - ext, 2),
            "overrun_20pct_left_mean_isp_m_s": round(2.8 - 0.2 * 2 * dm_yr, 2),
        },
    }

    # ---------------- WE 6.4 drag-sail trade (deployed at end of mission at 513 km)
    # Effective drag area of a sail of deployed area S, plus the bus (0.07 m2 behind B):
    #   face-on (upper bound) f = 1.0; random tumbling flat plate f = 0.5 (mean projected
    #   area of a plate = half its one-sided area, as X-1); f = 0.38 (SpaceCDF disposal.py
    #   flutter/tumble calibration, quoted as a design value, primary source not checked).
    A_bus = 0.07
    sails = {"1.0 m2 / 0.25 kg class": (1.0, 0.25), "2.2 m2 / 0.285 kg class": (2.2, 0.285)}
    sail_rows = {}
    for name, (S, ms) in sails.items():
        row = {}
        for f in (1.0, 0.5, 0.38):
            m = m_dry + ms
            B = m / (cd * (A_bus + f * S))
            Lm = base.lifetime_circular(H0 * 1e3, B, 1.0)
            Ls = base.lifetime_circular(H0 * 1e3, B, SOLMIN)
            row[f"f{f}"] = {"B_kg_m2": round(B, 2), "life_mean_yr": round(Lm, 3),
                            "life_solmin_yr": round(Ls, 3),
                            "area_time_post_mission_solmin_m2yr": round((A_bus + f * S) * Ls, 3)}
        sail_rows[name] = row
    # area for 5 yr at solar minimum (1/B scaling makes it closed-form: L proportional to B)
    L_nat_min = base.lifetime_circular(H0 * 1e3, B0, SOLMIN)
    req = {}
    for f in (1.0, 0.5, 0.38):
        # lifetime ∝ B -> need B5 = B0 * 5 / L_nat_min (mass incl. 0.25 kg sail)
        B5 = 77.9 * 5.0 / L_nat_min
        A_tot = (m_dry + 0.25) / (cd * B5)
        req[f"f{f}"] = round((A_tot - A_bus) / f, 3)
    B5 = B0 * 5.0 / L_nat_min
    A5 = m_dry / (cd * B5)
    res_p3 = {"B_needed_kg_m2": round(B5, 1), "A_eff_needed_m2": round(A5, 3),
              "added_eff_area_m2": round(A5 - A_bus, 3),
              "deployed_f0p5_m2": round((A5 - A_bus) / 0.5, 2),
              "deployed_f0p38_m2": round((A5 - A_bus) / 0.38, 2)}
    sweep = []
    for S in np.round(np.arange(0.0, 5.01, 0.25), 2):
        B = (m_dry + 0.25) / (cd * (A_bus + 0.5 * S))
        sweep.append({"S_m2": float(S), "life_mean_yr": round(base.lifetime_circular(H0 * 1e3, B, 1.0), 3),
                      "life_solmin_yr": round(base.lifetime_circular(H0 * 1e3, B, SOLMIN), 3)})
    # propulsive comparison: post-mission area-time product at solar minimum
    L_disp_min = base.lifetime_eccentric(H0 * 1e3, HP * 1e3, B0, SOLMIN)
    res["WE6_4"] = {
        "sails": sail_rows,
        "sail_area_needed_for_5yr_solmin_m2": req,
        "natural_solmin_yr": round(L_nat_min, 2),
        "propulsive_post_mission_area_time_solmin_m2yr": round(A_bus * L_disp_min, 3),
        "natural_post_mission_area_time_solmin_m2yr": round(A_bus * L_nat_min, 3),
        "check_one_over_B_scaling": "lifetime proportional to B for a fixed density profile",
        "sweep_f0p5": sweep,
        "P3_massless_sail": res_p3,
    }

    # weighted decision matrix (scores 1-5, weights sum to 1) -- judgement, documented
    crit = [("Meets 5 yr at solar minimum with margin", 0.25),
            ("Probability of successful disposal", 0.20),
            ("Collision cross-section x time after mission", 0.15),
            ("Mass and volume on a full 6U", 0.15),
            ("Independence from a working bus at end of life", 0.10),
            ("Re-use of existing hardware and cards", 0.10),
            ("Flight heritage of the device class", 0.05)]
    scores = {"Propulsive (baseline)": [4, 3, 5, 5, 2, 5, 4],
              "Drag sail 2.2 m2": [4, 3, 2, 3, 4, 2, 4],
              "Propulsive + sail backup": [5, 5, 3, 2, 4, 3, 4],
              "Natural decay only": [1, 5, 1, 5, 5, 5, 5]}
    tot = {k: round(sum(w * s for (_, w), s in zip(crit, v)), 2) for k, v in scores.items()}
    # must-pass gate applied before scoring: residual lifetime < 5 yr at solar minimum
    gate = {"Propulsive (baseline)": True, "Drag sail 2.2 m2": True,
            "Propulsive + sail backup": True, "Natural decay only": False}
    res["decision_matrix"] = {"criteria": crit, "scores": scores, "weighted": tot, "gate_5yr_solmin": gate,
                              "check_weights_sum": round(sum(w for _, w in crit), 2)}

    # ---------------- WE 6.5 probability of successful disposal (series RBD)
    # [ASSUMPTION] unit reliabilities over the 2-year mission (end of mission), D4 to replace.
    units = {"Propulsion (thruster, power unit, two neutralisers, reservoir heater)": 0.960,
             "AOCS for inertial hold (star tracker, gyro, 3 of 4 wheels)": 0.980,
             "EPS (battery, regulation, propulsion line)": 0.990,
             "OBC (cold-redundant pair)": 0.995,
             "TT&C commanding (two transponders)": 0.995,
             "No disabling debris or meteoroid impact": 0.998}
    p2 = math.prod(units.values())
    lam = {k: -math.log(v) / 2.0 for k, v in units.items()}     # per year, exponential model
    def p_at(t):
        return math.prod(math.exp(-l * t) for l in lam.values())
    # independent check: log-sum route
    p2_log = math.exp(sum(math.log(v) for v in units.values()))
    res["WE6_5"] = {
        "units_R_2yr": units,
        "P_disposal_2yr": round(p2, 3),
        "check_logsum": round(p2_log, 3),
        "P_disposal_1yr_midmission": round(p_at(1.0), 3),
        "P_disposal_3yr_extension": round(p_at(3.0), 3),
        "P_disposal_2p5yr": round(p_at(2.5), 3),
        "t_at_P0p90_yr": round(math.log(0.90) / math.log(p2) * 2.0, 2),
        "propulsion_needed_for_3yr_P0p90": round(0.90 / (p_at(3.0) / math.exp(-lam[list(units)[0]] * 3.0)), 4),
        "propulsion_R2_equiv_for_3yr": None,
    }
    rp3 = res["WE6_5"]["propulsion_needed_for_3yr_P0p90"]
    res["WE6_5"]["propulsion_R2_equiv_for_3yr"] = round(rp3 ** (2.0 / 3.0), 4)
    show(res["WE6_1"]); show(res["arcs"]); show(res["burns"]); show(res["WE6_2"]); show(res["WE6_3"])
    show({k: v for k, v in res["WE6_4"].items() if k != "sweep_f0p5"}); show(res["decision_matrix"]["weighted"])
    show(res["WE6_5"])
    dump(res, HERE / "ch06_disposal_trade.out.json")


if __name__ == "__main__":
    main()
