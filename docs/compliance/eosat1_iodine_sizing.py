"""EOSAT-1 iodine electric propulsion baseline: sizing arithmetic.

Companion to docs/compliance/EOSAT1_IODINE_BASELINE.md. Every number the note
quotes as "calculated" comes from this script; inputs are tagged
[DATASHEET], [PAPER] (Rafalskyi et al. 2021), [CONFIG] (sim/configs/eosat1),
[S5] (books/S5 analysis outputs) or [ASSUMED].

Run:  python3 -I docs/compliance/eosat1_iodine_sizing.py   (writes the JSON next to it)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[2]
S5 = REPO / "books" / "S5-orbit-determination-control-propulsion" / "analysis"
sys.path.insert(0, str(S5))
import ch05_lifetime as L  # noqa: E402  (read-only use of S5's decay model)

G0 = 9.80665
MU = 398600.4418e9
RE = 6378.137e3
J2 = 1.08262668e-3

# ---------------------------------------------------------------- inputs
TH = {
    # [DATASHEET] ThrustMe NPT30-I2-1U brochure (c) 2021, satsearch listing, read 2026-12-04
    "thrust_range_mN": (0.3, 1.1), "isp_max_s": 2400.0, "total_impulse_Ns": 5500.0,
    "power_range_W": (35.0, 65.0), "wet_mass_kg": 1.2, "envelope_mm": (96, 96, 113),
    # [PAPER] Rafalskyi et al., Nature 599, 411-415 (2021)
    "F_nom_N": 0.8e-3, "P_nom_W": 55.0, "P_N1_cap_W": 60.0,
    "mdot_typ_kg_s": 0.07e-6, "burn_time_rated_h": 1500.0,
    "startup_loss_kg": 12e-6, "warmup_min": (10.0, 20.0),
    "tank_T_C": (80.0, 100.0), "tank_p_kPa": (2.0, 6.0), "ion_speed_m_s": 40e3,
    "neut_life_h": 3600.0, "qual_hours": 120.0, "qual_cycles": 109,
    "divergence_deg": (10.0, 15.0),
}
DRY_OLD = 12.0            # [CONFIG] prop.yaml sc_dry_mass_kg (incl. 1.15 kg module dry)
MOD_DRY_OLD = 1.15        # [CONFIG] prop.yaml header
PROP_OLD = 0.400          # [CONFIG] prop.yaml propellant_mass_kg
A_KM = 513.0              # [CONFIG] orbit.yaml altitude_km (prop.yaml radius convention)
INC_DEG = 97.39           # [CONFIG] orbit.yaml
N_REV_DAY = 15.24         # [S5] TLE mean motion used in ch14_ep_sizing.py
P_GEN_EOL = 45.1          # [S5]/[CONFIG] EOL orbit-average generation, worst beta (eps.yaml comment)
ECL_FRAC = 0.356          # [CONFIG] power_budget.py worst-beta eclipse fraction
LOAD_MANOEUVRE_W = 22.8   # [CONFIG] power_budget.py manoeuvre profile without propulsion
MARGIN_RATIO = 1.10       # [CONFIG] power_budget.py --min-margin-ratio default
BAT_WH = 100.0            # [CONFIG] eps.yaml battery capacity_wh

# Design choices [ASSUMED unless noted]
P_FIRE = TH["P_N1_cap_W"]     # budget firing power at the N1 cap
P_HTR = 20.0                  # reservoir warm-up heater
T_WARM_MIN = 12.0             # warm-up to 80 C (thermal estimate in the note, inside 10-20 min)
P_IGN, T_IGN_S = 35.0, 60.0   # ignition: neutraliser filament + RF start, no thrust
P_STBY = 2.0                  # PPU housekeeping while the prop line is on
T_LINE_ON_MIN = 45.0          # prop line on per arc (warm-up + ignition + firing + cool-off)
AOCS_EXTRA_W = 3.0            # slew/hold during firing vs NOMINAL (12 vs 9 W)
ARC_MIN = 20.0                # firing arc per orbit (power-limited, see power section)
RESIDUAL_FRAC = 0.05          # unusable iodine left in the matrix
ISP_D = TH["F_nom_N"] / (TH["mdot_typ_kg_s"] * G0)   # calculated design Isp

# ---------------------------------------------------------------- helpers


def v_circ(h_km):
    return math.sqrt(MU / (RE + h_km * 1e3))


def perigee_lowering_dv(h_km, hp_km):
    r1, rp = RE + h_km * 1e3, RE + hp_km * 1e3
    return math.sqrt(MU / r1) - math.sqrt(MU * (2 / r1 - 2 / (r1 + rp)))


def sinc(x):
    return 1.0 if abs(x) < 1e-12 else math.sin(x) / x


def main():
    out: dict = {"inputs": {k: v for k, v in TH.items()}}
    T_orb = 86400.0 / N_REV_DAY
    # ---- export check
    out["xv_e11"] = {
        "thrust_max_mN": TH["thrust_range_mN"][1], "thrust_limit_mN": 300.0,
        "isp_max_s": TH["isp_max_s"], "isp_limit_s": 1500.0,
        "power_max_W": TH["power_range_W"][1], "power_limit_W": 15000.0,
        "thrust_ratio_to_limit": TH["thrust_range_mN"][1] / 300.0,
        "controlled": (TH["thrust_range_mN"][1] > 300 and TH["isp_max_s"] > 1500)
        or TH["power_range_W"][1] > 15000,
    }
    # ---- unit masses
    io_cap = TH["mdot_typ_kg_s"] * TH["burn_time_rated_h"] * 3600.0
    unit_dry = TH["wet_mass_kg"] - io_cap
    dry_new_built = DRY_OLD - MOD_DRY_OLD + unit_dry
    unallocated_extra = DRY_OLD - dry_new_built
    m_dry = DRY_OLD              # dry allocation held at 12.0 kg (saving -> unallocated margin)
    m_io = io_cap
    m0 = m_dry + m_io
    out["mass"] = {
        "iodine_capacity_kg": io_cap, "isp_implied_by_rating_s": TH["total_impulse_Ns"] / (io_cap * G0),
        "unit_dry_kg": unit_dry, "dry_as_built_kg": dry_new_built,
        "saving_to_unallocated_kg": unallocated_extra, "sc_dry_kg": m_dry, "iodine_kg": m_io,
        "wet_kg": m0, "old_module_wet_kg": MOD_DRY_OLD + PROP_OLD,
        "new_module_wet_kg": TH["wet_mass_kg"],
        "iodine_volume_cm3_at_4p9": m_io / 4.9e-3,
    }
    # ---- performance
    ve = ISP_D * G0
    accel = TH["F_nom_N"] / m0
    arc_s = ARC_MIN * 60.0
    dv_arc = accel * arc_s
    phi = math.pi * arc_s / T_orb            # half-angle of the arc
    eff_apsis = (1 + sinc(phi)) / 2          # perigee lowering from an arc centred on apogee
    eff_e = sinc(phi)                        # eccentricity-vector change from an arc
    out["performance"] = {
        "isp_design_s": ISP_D, "ve_m_s": ve, "accel_m_s2": accel, "T_orb_s": T_orb,
        "arc_s": arc_s, "arc_deg": 2 * math.degrees(phi), "dv_per_arc_m_s": dv_arc,
        "eff_perigee_lowering": eff_apsis, "eff_ecc": eff_e,
        "jet_power_W": TH["F_nom_N"] * TH["ion_speed_m_s"] / 2,
        "jet_power_at_design_isp_W": TH["F_nom_N"] * ve / 2,
        "thrust_to_power_mN_kW": TH["F_nom_N"] / P_FIRE * 1e6,
    }
    # ---- J2 apsidal rate
    a = RE + A_KM * 1e3
    n = math.sqrt(MU / a**3)
    i = math.radians(INC_DEG)
    wdot = 0.75 * n * J2 * (RE / a) ** 2 * (5 * math.cos(i) ** 2 - 1)   # rad/s
    out["j2"] = {"argp_rate_deg_day": math.degrees(wdot) * 86400}
    # ---- dv budget
    drag = 15.113780678904005             # [S5] ch10_budget_out.json, 2 yr
    disp_imp = perigee_lowering_dv(A_KM, 390.0)
    lines = {
        "Drag make-up, 2 years": (drag, 1.0),
        "SMA/LTAN biasing": (3.0, 1.0),
        "Collision avoidance (6 events)": (0.6, 1.0),
        "Commissioning and calibration": (1.0, 1.0),
        "Eccentricity control": (1.5, eff_e),
        "End-of-life disposal 513 -> 390 km perigee": (disp_imp, eff_apsis),
    }
    rows = {k: {"impulsive": v, "efficiency": e, "low_thrust": v / e} for k, (v, e) in lines.items()}
    sub_old = sum(v for v, _ in lines.values())
    sub = sum(r["low_thrust"] for r in rows.values())
    m5 = 0.05 * sub
    r10 = 0.10 * (sub + m5)
    total = sub + m5 + r10
    out["budget"] = {"lines": rows, "subtotal_old_impulsive": sub_old, "subtotal": sub,
                     "margin5": m5, "reserve10": r10, "total": total,
                     "total_old": 64.14194339879883}
    # disposal with a fixed (untracked) burn centre over the campaign
    n_disp_arcs = rows["End-of-life disposal 513 -> 390 km perigee"]["low_thrust"] / dv_arc
    days_disp = n_disp_arcs / N_REV_DAY
    rot = abs(wdot) * days_disp * 86400.0
    eff_fixed = (1 + sinc(phi) * sinc(rot / 2)) / 2
    out["disposal"] = {
        "dv_impulsive": disp_imp, "dv_tracked": disp_imp / eff_apsis,
        "dv_fixed_centre": disp_imp / eff_fixed, "eff_fixed": eff_fixed,
        "arcs": n_disp_arcs, "days_one_arc_per_orbit": days_disp,
        "apsis_drift_deg": math.degrees(rot),
        "life_min_yr": L.life_eccentric(390.0, A_KM, L.B_CFG, L.MIN_SCALE),
        "life_mean_yr": L.life_eccentric(390.0, A_KM, L.B_CFG, 1.0),
        "option_360km_dv_impulsive": perigee_lowering_dv(A_KM, 360.0),
        "option_360km_dv_tracked": perigee_lowering_dv(A_KM, 360.0) / eff_apsis,
        "option_360km_life_min_yr": L.life_eccentric(360.0, A_KM, L.B_CFG, L.MIN_SCALE),
    }
    # ---- propellant
    def prop_for(dv, m_start):
        return m_start * (1 - math.exp(-dv / ve))
    n_arcs_total = total / dv_arc
    startup = n_arcs_total * TH["startup_loss_kg"]
    m_need_dv = prop_for(total, m_dry + m_io)
    m_need = (m_need_dv + startup) / (1 - RESIDUAL_FRAC)
    cap_dv = ve * math.log(m0 / m_dry)
    cap_dv_after_losses = ve * math.log((m_dry + m_io * (1 - RESIDUAL_FRAC) - startup) / m_dry)
    out["propellant"] = {
        "for_dv_kg": m_need_dv, "startup_losses_kg": startup, "residual_frac": RESIDUAL_FRAC,
        "required_kg": m_need, "loaded_kg": m_io, "ratio_loaded_to_required": m_io / m_need,
        "capability_dv_m_s": cap_dv, "capability_after_losses_m_s": cap_dv_after_losses,
        "dv_margin_m_s": cap_dv_after_losses - total,
    }
    # ---- impulse, time, cycles, per manoeuvre
    per = {}
    for k, r in rows.items():
        dv = r["low_thrust"]
        t = m0 * dv / TH["F_nom_N"]
        per[k] = {"dv": dv, "impulse_Ns": m0 * dv, "fire_h": t / 3600.0, "arcs": t / arc_s,
                  "days_one_arc_per_orbit": t / arc_s / N_REV_DAY}
    I_tot = m0 * total
    t_tot = I_tot / TH["F_nom_N"]
    out["time"] = {
        "per_line": per, "impulse_total_Ns": I_tot,
        "impulse_frac_of_rating": I_tot / TH["total_impulse_Ns"],
        "fire_total_h": t_tot / 3600.0, "fire_frac_of_rated_h": t_tot / 3600.0 / TH["burn_time_rated_h"],
        "cycles": n_arcs_total, "cycles_vs_qual": n_arcs_total / TH["qual_cycles"],
        "hours_vs_qual": t_tot / 3600.0 / TH["qual_hours"],
        "neut_frac": t_tot / 3600.0 / TH["neut_life_h"],
        "energy_firing_kWh": P_FIRE * t_tot / 3.6e6,
    }
    # ---- power
    e_arc = {
        "warmup_Wh": P_HTR * T_WARM_MIN / 60.0,
        "ignition_Wh": P_IGN * T_IGN_S / 3600.0,
        "firing_Wh": P_FIRE * ARC_MIN / 60.0,
        "standby_Wh": P_STBY * T_LINE_ON_MIN / 60.0,
        "aocs_extra_Wh": AOCS_EXTRA_W * ARC_MIN / 60.0,
    }
    e_tot = sum(e_arc.values())
    p_prop_avg = e_tot / (T_orb / 3600.0)
    load = LOAD_MANOEUVRE_W + p_prop_avg
    p_allow = P_GEN_EOL / MARGIN_RATIO - LOAD_MANOEUVRE_W
    max_arc_min = (p_allow * T_orb / 3600.0 - (e_tot - e_arc["firing_Wh"] - e_arc["aocs_extra_Wh"])) \
        / (P_FIRE + AOCS_EXTRA_W) * 60.0
    sun_frac = 1 - ECL_FRAC
    p_day = P_GEN_EOL / sun_frac
    fire_deficit = LOAD_MANOEUVRE_W + P_FIRE + P_STBY + AOCS_EXTRA_W - p_day
    ecl_wh = LOAD_MANOEUVRE_W * ECL_FRAC * T_orb / 3600.0
    dod = (max(fire_deficit, 0) * ARC_MIN / 60.0 + ecl_wh) / BAT_WH
    old_prop_avg = 2.98  # [CONFIG] power_budget.py manoeuvre profile, old module
    out["power"] = {
        "per_arc": e_arc, "per_arc_total_Wh": e_tot, "prop_orbit_avg_W": p_prop_avg,
        "load_orbit_avg_W": load, "gen_W": P_GEN_EOL, "ratio": P_GEN_EOL / load,
        "allowed_prop_avg_W_at_1p10": p_allow, "max_arc_min_at_1p10": max_arc_min,
        "p_gen_daylight_W": p_day, "sunlit_firing_balance_W": -fire_deficit,
        "eclipse_Wh": ecl_wh, "worst_dod_per_orbit": dod,
        "eclipse_firing_Wh": (P_FIRE + LOAD_MANOEUVRE_W + P_STBY + AOCS_EXTRA_W) * ARC_MIN / 60,
        "old_prop_avg_W": old_prop_avg,
        "sunlit_min": sun_frac * T_orb / 60.0,
        "sequence_min": T_WARM_MIN + T_IGN_S / 60.0 + ARC_MIN,
    }
    # ---- thermal (lumped estimate; the simulator network is the check)
    C_res, G_res = 200.0, 0.057       # [ASSUMED] reservoir node J/K, link to module W/K
    t_warm = -C_res / G_res * math.log(1 - (80.0 - 15.0) / (P_HTR / G_res))
    out["thermal"] = {
        "reservoir_C_J_K": C_res, "reservoir_G_W_K": G_res, "tau_s": C_res / G_res,
        "warmup_15_to_80C_s": t_warm, "hold_90C_W": G_res * (90.0 - 20.0),
        "module_heat_firing_W": P_FIRE - TH["F_nom_N"] * TH["ion_speed_m_s"] / 2 - 3.5,
        "iodine_vp_kPa": {str(tc): iodine_vp_kpa(tc) for tc in (20, 50, 80, 90, 100)},
    }
    # ---- AOCS
    offset = 0.005
    tq = TH["F_nom_N"] * offset
    out["aocs"] = {"torque_uNm_5mm": tq * 1e6, "momentum_per_arc_mNms": tq * arc_s * 1e3,
                   "wheel_capacity_mNms": 30.0, "old_torque_uNm": 0.33 * offset * 1e6}
    # ---- CAM
    dv_cam = 0.1
    t_cam = m0 * dv_cam / TH["F_nom_N"]
    out["cam"] = {"dv": dv_cam, "fire_min": t_cam / 60.0,
                  "lead_min": T_WARM_MIN + T_IGN_S / 60 + t_cam / 60,
                  "alongtrack_km_after_1_orbit": 3 * dv_cam * T_orb / 1e3,
                  "old_burn_s": (PROP_OLD + DRY_OLD) * dv_cam / 0.33}
    return out


def iodine_vp_kpa(t_c: float) -> float:
    """Iodine (solid) vapour pressure, two-point Clausius-Clapeyron fit.

    Anchors: 0.0413 kPa at 25 C and 12.07 kPa at the 113.7 C triple point
    (CRC Handbook values); B = 7383 K is a sublimation enthalpy of 61 kJ/mol.
    Reproduces the paper's 2-6 kPa at 80-100 C.
    """
    A, B = 21.576, 7383.0
    return math.exp(A - B / (t_c + 273.15))


if __name__ == "__main__":
    res = main()
    (HERE.parent / "eosat1_iodine_sizing_out.json").write_text(
        json.dumps(res, indent=2, default=list) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2, default=list))
