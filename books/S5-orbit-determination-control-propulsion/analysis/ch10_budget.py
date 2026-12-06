#!/usr/bin/env python3
"""S5 Ch 10: EOSAT-1 Delta-v budget, line by line, with capability, propellant, firing time and cycles.

Iodine baseline (prop.yaml since 2026-12-04): impulsive lines as before (drag make-up recomputed from
the design density and B = 77.9 kg/m2); arc efficiencies from ch09_common (20-min arcs, eta_ecc for
eccentricity control, eta_apsis for the disposal); margin roll-up in the order prop.yaml uses (5 % on
the deterministic subtotal, 10 % reserve on the sum). Capability by the rocket equation at constant
Isp, full load and after the residual (residual_propellant_kg) and start-up losses (12 mg per start,
Rafalskyi et al. 2021). Iodine use, total impulse, firing time, cycles, neutraliser hours and firing
energy against the published ratings; per-manoeuvre arcs and days. The simulator's measured iodine
use per arc (213 mg, design note section 11.1 [SIM]) is carried as an input for the second check.

Former baseline (key 'former'): the LMP-103S blowdown budget the chapter keeps as a worked comparison,
computed from ch09_common.FORMER_MONOPROP: capability by the mean-Isp rocket equation and by the
integrated blowdown; propellant check in mission order; the 5 g arm-interlock floor.
Run: python3 -I ch10_budget.py
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import (MU, RE, G0, YEAR_S, ARC_S, STARTUP_LOSS_KG, RATED_IMPULSE_NS, RATED_HOURS,
                         QUAL_HOURS, QUAL_CYCLES, NEUT_LIFE_H, former_prop, iodine, tle_elements,
                         arc_half_angle, eta_apsis, eta_ecc, r_prop, blowdown_state, spend, dump)

prop = former_prop()
io = iodine()
tle = tle_elements()
r = r_prop(); v = math.sqrt(MU / r)
rho, B = 6.45e-13, 77.9
aD = rho * v**2 / (2 * B)
drag_yr = aD * YEAR_S
rp = RE + 390e3
dv_disp = v - math.sqrt(MU * (2 / r - 2 / (r + rp)))
lines = [("Drag make-up, 2 years", 2 * drag_yr), ("SMA/LTAN biasing", 3.0),
         ("Collision avoidance (6 events)", 0.6), ("Commissioning and calibration", 1.0),
         ("Eccentricity control", 1.5), ("End-of-life disposal 513 -> 390 km perigee", dv_disp)]
sub = sum(x for _, x in lines)
m5 = 0.05 * sub
res10 = 0.10 * (sub + m5)
total = sub + m5 + res10

# ---------------------------------------------------------------- iodine baseline
phi = arc_half_angle(ARC_S, tle["period_s"])
eff = {"Drag make-up, 2 years": 1.0, "SMA/LTAN biasing": 1.0, "Collision avoidance (6 events)": 1.0,
       "Commissioning and calibration": 1.0, "Eccentricity control": eta_ecc(phi),
       "End-of-life disposal 513 -> 390 km perigee": eta_apsis(phi)}
io_lines = {k: {"impulsive": x, "efficiency": eff[k], "low_thrust": x / eff[k]} for k, x in lines}
io_sub = sum(v["low_thrust"] for v in io_lines.values())
io_m5 = 0.05 * io_sub
io_r10 = 0.10 * (io_sub + io_m5)
io_total = io_sub + io_m5 + io_r10
m0, mdry, ve, F = io["m0"], io["m_dry"], io["ve"], io["F"]
dv_arc = io["accel"] * ARC_S
n_cycles = io_total / dv_arc
startup = n_cycles * STARTUP_LOSS_KG
m_for_dv = m0 * (1 - math.exp(-io_total / ve))
m_req = m_for_dv + startup + io["m_res"]
cap_full = ve * math.log(m0 / mdry)
cap_above_res = ve * math.log(m0 / (mdry + io["m_res"]))
cap_after_losses = ve * math.log((m0 - startup) / (mdry + io["m_res"]))   # residual stays aboard; start-up iodine leaves without thrust
I_used = m0 * io_total
t_fire = I_used / F
sim_mg_per_arc = 213.0          # [SIM] design note 11.1: firing + start + cool-down loss per arc
m_sim = n_cycles * sim_mg_per_arc * 1e-6 + io["m_res"]
per = {}
for k, v in io_lines.items():
    t = m0 * v["low_thrust"] / F
    per[k] = {"dv": v["low_thrust"], "impulse_Ns": m0 * v["low_thrust"], "fire_h": t / 3600,
              "arcs": t / ARC_S, "days_one_per_orbit": t / ARC_S / tle["n_rev_day"]}
cam_t = m0 * 0.1 / F
per["Collision avoidance, per event (0.1 m/s)"] = {"dv": 0.1, "impulse_Ns": m0 * 0.1, "fire_h": cam_t / 3600,
                                                   "arcs": cam_t / ARC_S, "fire_min": cam_t / 60}
iod = {"phi_deg": math.degrees(phi), "eta_ecc": eta_ecc(phi), "eta_apsis": eta_apsis(phi),
       "lines": io_lines, "subtotal": io_sub, "margin5": io_m5, "reserve10": io_r10, "total": io_total,
       "increase_over_impulsive_m_s": io_total - total,
       "dv_per_arc_m_s": dv_arc, "cycles": n_cycles,
       "iodine_for_dv_kg": m_for_dv, "startup_losses_kg": startup, "residual_kg": io["m_res"],
       "iodine_required_kg": m_req, "iodine_loaded_kg": io["m_p"], "load_over_required": io["m_p"] / m_req,
       "cap_full_m_s": cap_full, "cap_above_residual_m_s": cap_above_res,
       "cap_after_residual_and_startup_m_s": cap_after_losses,
       "margin_dv_m_s": cap_after_losses - io_total,
       "sim_mg_per_arc": sim_mg_per_arc, "iodine_sim_kg": m_sim, "load_over_sim": io["m_p"] / m_sim,
       "impulse_used_Ns": I_used, "impulse_frac": I_used / RATED_IMPULSE_NS,
       "fire_h": t_fire / 3600, "fire_frac": t_fire / 3600 / RATED_HOURS,
       "neut_frac": t_fire / 3600 / NEUT_LIFE_H,
       "cycles_over_qual": n_cycles / QUAL_CYCLES, "hours_over_qual": t_fire / 3600 / QUAL_HOURS,
       "life_test_cycles_1p5": 1.5 * n_cycles,
       "energy_kWh": io["P"] * t_fire / 3.6e6, "per_manoeuvre": per,
       "disposal_reserve_policy_m_s": io_lines["End-of-life disposal 513 -> 390 km perigee"]["low_thrust"] * 1.10,
       "disposal_reserve_hours": per["End-of-life disposal 513 -> 390 km perigee"]["fire_h"] * 1.10,
       "disposal_reserve_cycles": per["End-of-life disposal 513 -> 390 km perigee"]["arcs"] * 1.10}
m_dry, m_p0 = prop["sc_dry_mass_kg"], prop["propellant_mass_kg"]
isp_m = 0.5 * (prop["isp_bol_s"] + prop["isp_eol_s"])
cap_mean = isp_m * G0 * math.log((m_dry + m_p0) / m_dry)
# blowdown capability
m_p, cap_bd = m_p0, 0.0
while m_p > 1e-7:
    p, isp, f = blowdown_state(prop, m_p)
    dm = min(1e-5, m_p)
    cap_bd += isp * G0 * math.log((m_dry + m_p) / (m_dry + m_p - dm))
    m_p -= dm
# 5 g floor
floor = prop["interlocks"]["prop_min_g"] * 1e-3
m_p, cap_floor = m_p0, 0.0
while m_p > floor + 1e-7:
    p, isp, f = blowdown_state(prop, m_p)
    dm = min(1e-5, m_p - floor)
    cap_floor += isp * G0 * math.log((m_dry + m_p) / (m_dry + m_p - dm))
    m_p -= dm
out = {"drag_rate_m_s_per_yr": drag_yr, "aD_m_s2": aD, "v_m_s": v,
       "lines": {k: x for k, x in lines}, "subtotal": sub, "margin5": m5, "reserve10": res10,
       "total": total, "factor": 1.05 * 1.10, "iodine": iod}
fo = {"cap_mean_isp": cap_mean, "cap_blowdown": cap_bd,
       "cap_blowdown_5g_floor": cap_floor, "floor_loss_m_s": cap_bd - cap_floor,
       "margin_mean": cap_mean - total, "margin_mean_pct": 100 * (cap_mean - total) / total,
       "margin_bd": cap_bd - total, "margin_bd_pct": 100 * (cap_bd - total) / total,
       "margin_floor": cap_floor - total,
       "disposal_reserve_policy": dv_disp * 1.10,
       "isp_mean": isp_m}
out["former"] = fo
# propellant check in mission order
active = (sub - dv_disp) * 1.05 * 1.10
m_a, t_a = spend(prop, m_p0, active, dt=0.02)
p_a, _, _ = blowdown_state(prop, m_a)
m_d, t_d = spend(prop, m_a, dv_disp, dt=0.02)
p_d, _, _ = blowdown_state(prop, m_d)
m_dm, _ = spend(prop, m_d, dv_disp * (1.05 * 1.10 - 1), dt=0.02)
fo["propellant_check"] = {"active_dv_with_margins": active, "active_used_kg": m_p0 - m_a,
                           "p_after_active_bar": p_a, "disposal_used_kg": m_a - m_d,
                           "left_after_disposal_kg": m_d, "p_after_disposal_bar": p_d,
                           "left_after_disposal_margins_kg": m_dm,
                           "disposal_margin_share_m_s": dv_disp * (1.05 * 1.10 - 1)}
# propellant volume/ullage
vol_p = m_p0 / prop["propellant_density_kg_m3"] * 1e6
fo["tank"] = {"prop_volume_cm3": vol_p, "ullage_cm3": prop["tank_volume_cm3"] - vol_p}
dump("ch10_budget", out)
print(json.dumps(out, indent=1))
