#!/usr/bin/env python3
"""S5 Ch 9: impulsive manoeuvre numbers for EOSAT-1.

Computes: circular speed and mean motion at the prop.yaml radius convention; Delta-v to raise a
by 1 km (linear Gauss form, checked by exact vis-viva Hohmann); firing time and arc count on the
iodine baseline (prop.yaml, 0.8 mN), and burn times on the FORMER monopropellant baseline (BOL and
EOL thrust, checked by the blowdown model; values from ch09_common.FORMER_MONOPROP); the 0.05 deg
inclination change and its LTAN equivalent; the perigee-lowering disposal (H4a) flown as 20-min
arcs centred on the drifting apogee, and the former six-part split; Edelbaum low-thrust transfer for
the iodine thruster and an FEEP-class unit; the apsidal drift of the disposal orbit.
Run: python3 -I ch09_impulsive.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import (MU, RE, J2, G0, YEAR_S, SUN_RATE, ARC_S, tle_elements, r_prop,
                         former_prop, iodine, arc_half_angle, eta_apsis, eta_ecc, sinc,
                         blowdown_state, spend, dump)

prop = former_prop()          # former monopropellant baseline, explicit values
io = iodine()                 # live iodine baseline from prop.yaml
tle = tle_elements()
r = r_prop()
v = math.sqrt(MU / r)
n = math.sqrt(MU / r**3)
out = {"r_m": r, "v_circ_m_s": v, "n_rad_s": n, "T_tle_s": tle["period_s"]}

# (a) raise a by 1 km
da = 1000.0
dv_lin = v * da / (2 * r)
# exact two-burn Hohmann between circular r and r+da
r2 = r + da
at = (r + r2) / 2
dv1 = math.sqrt(MU * (2 / r - 1 / at)) - v
dv2 = math.sqrt(MU / r2) - math.sqrt(MU * (2 / r2 - 1 / at))
# single tangential burn giving a = r + da (apogee raised by 2 da)
dv_single = math.sqrt(MU * (2 / r - 1 / (r + da))) - v
out["raise_1km"] = {"dv_linear_m_s": dv_lin, "dv_hohmann_total_m_s": dv1 + dv2,
                    "dv_hohmann_1_m_s": dv1, "dv_hohmann_2_m_s": dv2,
                    "dv_single_tangential_m_s": dv_single}
m_wet = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
f_bol = prop["thrust_bol_n"]
f_eol = f_bol * prop["tank_pressure_eol_bar"] / prop["tank_pressure_bol_bar"]
t_bol = m_wet * dv_single / f_bol
m_eol = prop["sc_dry_mass_kg"]
t_eol = m_eol * dv_single / f_eol
# check by blowdown model: BOL state, and near-empty state (5 g left)
_, t_bol_bd = spend(prop, prop["propellant_mass_kg"], dv_single)
_, t_eol_bd = spend(prop, 0.010, dv_single)
out["burn_time_1km"] = {"m_wet_kg": m_wet, "F_bol_N": f_bol, "F_eol_N": f_eol,
                        "t_bol_const_s": t_bol, "t_eol_const_s": t_eol,
                        "t_bol_blowdown_s": t_bol_bd, "t_eol_blowdown_10g_s": t_eol_bd}

# iodine baseline: firing time and arcs for the 1 km raise
T = tle["period_s"]
phi = arc_half_angle(ARC_S, T)
dv_arc = io["accel"] * ARC_S
out["iodine"] = {"m0_kg": io["m0"], "F_N": io["F"], "isp_s": io["isp"], "ve_m_s": io["ve"],
                 "accel_m_s2": io["accel"], "arc_s": ARC_S, "dv_per_arc_m_s": dv_arc,
                 "arc_deg": 2 * math.degrees(phi), "phi_deg": math.degrees(phi),
                 "eta_apsis": eta_apsis(phi), "eta_ecc": eta_ecc(phi),
                 "da_per_arc_m": 2 * r * dv_arc / v,
                 "t_1km_s": io["m0"] * dv_single / io["F"],
                 "arcs_1km": io["m0"] * dv_single / io["F"] / ARC_S,
                 "mp_1km_g": 1e3 * io["m0"] * (1 - math.exp(-dv_single / io["ve"])),
                 "former_to_iodine_time_ratio": (io["m0"] * dv_single / io["F"]) / t_bol}
# planner default: one arc, PROP_SET_BURN 0.078 m/s
out["planner_0078"] = {"dv_m_s": 0.078, "t_s": io["m0"] * 0.078 / io["F"],
                       "da_m": 2 * r * 0.078 / v}
# 0.85 m/s former planner default burn (former baseline)
_, t085 = spend(prop, prop["propellant_mass_kg"], 0.85)
out["planner_085"] = {"t_bol_blowdown_s": t085, "t_const_s": m_wet * 0.85 / f_bol,
                      "da_m": 2 * r * 0.85 / v}

# (d) inclination change 0.05 deg
di = math.radians(0.05)
dv_i = 2 * v * math.sin(di / 2)
cap = 66.9                                   # former capability, mean Isp (NUMBERS H2a)
cap_io = io["ve"] * math.log(io["m0"] / io["m_dry"])    # iodine full-load capability
i = math.radians(tle["inc_deg"])
k = SUN_RATE / math.cos(i)          # node-rate constant, so that k cos i = Sun rate
d_node_rate = -k * math.sin(i) * di  # rad/s per +0.05 deg
ltan_min_per_year = math.degrees(d_node_rate) * YEAR_S * 4.0
f_i = dv_i / cap
out["inc_005"] = {"dv_m_s": dv_i, "fraction_of_66p9": f_i,
                  "capability_iodine_m_s": cap_io, "fraction_of_iodine_cap": dv_i / cap_io,
                  "iodine_g": 1e3 * io["m0"] * (1 - math.exp(-dv_i / io["ve"])),
                  "arcs": dv_i / dv_arc,
                  "node_rate_change_deg_day": math.degrees(d_node_rate) * 86400,
                  "ltan_drift_min_per_year": ltan_min_per_year,
                  "dv_small_angle_m_s": v * di}
# propellant for it at BOL mean Isp
isp_mean = 0.5 * (prop["isp_bol_s"] + prop["isp_eol_s"])
out["inc_005"]["propellant_kg_mean_isp"] = m_wet * (1 - math.exp(-dv_i / (isp_mean * G0)))

# combined plane change + 1 km raise at one burn vs separate
dv_comb = math.sqrt(v**2 + (v + dv_single)**2 - 2 * v * (v + dv_single) * math.cos(di))
out["combined"] = {"dv_combined_m_s": dv_comb, "dv_separate_m_s": dv_single + dv_i}

# disposal burn H4a
rp = RE + 390e3
dv_disp = v - math.sqrt(MU * (2 / r - 2 / (r + rp)))
dv_disp_lin = v * (r - rp) / (4 * r)
out["disposal"] = {"dv_m_s": dv_disp, "dv_linear_m_s": dv_disp_lin, "per_burn_6_m_s": dv_disp / 6}
# iodine: disposal flown as arcs centred on the current apogee (tracked) or at a fixed centre
dv_disp_arcs = dv_disp / eta_apsis(phi)
n_arcs = io["m0"] * dv_disp_arcs / io["F"] / ARC_S
days = n_arcs / tle["n_rev_day"]
# apsidal and nodal drift of the 513 x 390 orbit (J2)
a_d = (r + rp) / 2
e_d = (r - rp) / (r + rp)
n_d = math.sqrt(MU / a_d**3)
p_d = a_d * (1 - e_d**2)
wdot = 0.75 * n_d * J2 * (RE / p_d) ** 2 * (5 * math.cos(i) ** 2 - 1)
out["disposal_orbit"] = {"a_km": a_d / 1e3, "e": e_d, "omega_dot_deg_day": math.degrees(wdot) * 86400}
# eccentricity per burn: after k burns e_k = k*e_1 approx
out["disposal_orbit"]["e_after_1_burn"] = 2 * (dv_disp / 6) / v
# apsidal rate at the start of the campaign (circular 513 km, the design note's figure)
n_c = math.sqrt(MU / r**3)
wdot0 = 0.75 * n_c * J2 * (RE / r) ** 2 * (5 * math.cos(i) ** 2 - 1)
rot = abs(wdot0) * days * 86400
eta_fixed = (1 + sinc(phi) * sinc(rot / 2)) / 2
out["disposal_arcs"] = {"eta_apsis": eta_apsis(phi), "dv_tracked_m_s": dv_disp_arcs,
                        "arcs": n_arcs, "days_one_per_orbit": days,
                        "firing_h": n_arcs * ARC_S / 3600,
                        "omega_dot_start_deg_day": math.degrees(wdot0) * 86400,
                        "apsis_rotation_deg": math.degrees(rot),
                        "eta_fixed_centre": eta_fixed, "dv_fixed_centre_m_s": dv_disp / eta_fixed,
                        "iodine_g_rocket_eq": 1e3 * io["m0"] * (1 - math.exp(-dv_disp_arcs / io["ve"])),
                        "sunlit_arc_deg": 360 * (1 - 0.356),
                        "room_for_centre_to_move_deg": 360 * (1 - 0.356) - 2 * math.degrees(phi)}

# Edelbaum: the iodine thruster lowering 513 km -> 390 km circular (continuous, and at one
# 20-min arc per orbit), and an FEEP-class unit for comparison, plus 0.05 deg
v1 = math.sqrt(MU / rp)
dv_ed_coplanar = abs(v1 - v)
dv_ed_i = math.sqrt(v**2 + v1**2 - 2 * v * v1 * math.cos(math.pi / 2 * di))
F_feep, isp_feep = 350e-6, 2500.0
t_days = io["m0"] * dv_ed_coplanar / F_feep / 86400
mp_feep = io["m0"] * (1 - math.exp(-dv_ed_coplanar / (isp_feep * G0)))
dv_ed_raise = v * da / (2 * r) * 2   # coplanar circle-to-circle 1 km: |v1-v2| = v da/(2r)
t_io = io["m0"] * dv_ed_coplanar / io["F"]
out["edelbaum_iodine"] = {"t_continuous_days": t_io / 86400,
                          "t_arcs_days": t_io / ARC_S / tle["n_rev_day"],
                          "arcs": t_io / ARC_S,
                          "iodine_g": 1e3 * io["m0"] * (1 - math.exp(-dv_ed_coplanar / io["ve"])),
                          "ratio_to_perigee_lowering_arcs": dv_ed_coplanar / dv_disp_arcs}
out["edelbaum"] = {"dv_coplanar_m_s": dv_ed_coplanar, "dv_with_005deg_m_s": dv_ed_i,
                   "t_continuous_days": t_days, "propellant_kg": mp_feep,
                   "dv_inc_only_low_thrust_m_s": math.pi / 2 * v * di,
                   "dv_circle_1km_low_thrust_m_s": abs(math.sqrt(MU / r) - math.sqrt(MU / (r + da)))}
# values quoted in the chapter text and Table 9.1
a_tle = tle["a_kepler"]
fb_loss = 0.005108   # perigee-lowering loss fraction of the longest disposal burn (ch09_finite_burn.py)
out["text_checks"] = {
    "v_ratio_r_vs_tle_pct": 100 * (math.sqrt(r / a_tle) - 1),
    "dv_1deg_m_s": 2 * v * math.sin(math.radians(1.0) / 2),
    "dv_1deg_over_capability": 2 * v * math.sin(math.radians(1.0) / 2) / cap,
    "ltan_98deg_min_per_yr": (98.0 - tle["inc_deg"]) / 0.05 * ltan_min_per_year,
    "da_per_m_s_m": 2 * r / v,
    "de_per_m_s": 2 / v,
    "drp_per_m_s_km": 4 * r / v / 1e3,
    "di_per_m_s_deg": math.degrees(1 / v),
    "dOmega_per_m_s_deg": math.degrees(1 / (v * math.sin(i))),
    "sin_i": math.sin(i),
    "alongtrack_per_mm_s_per_orbit_m": 3 * 1e-3 * tle["period_s"],
    "de_from_1p5_pair": 2 * 1.5 / v,
    "preheat_Wh": prop["catbed_heater_w"] * 1200 / 3600,
    "warmup_Wh_iodine": io["P_heater"] * 12 * 60 / 3600,
    "dv_1deg_over_iodine_cap": 2 * v * math.sin(math.radians(1.0) / 2) / cap_io,
    "disposal_linear_shortfall_pct": 100 * (1 - dv_disp_lin / dv_disp),
    "eol_time_ratio_expected": (prop["tank_pressure_bol_bar"] / prop["tank_pressure_eol_bar"]) * prop["sc_dry_mass_kg"] / m_wet,
    "thrust_ratio": prop["tank_pressure_bol_bar"] / prop["tank_pressure_eol_bar"],
    "isp_ratio": prop["isp_bol_s"] / prop["isp_eol_s"],
    "disposal_arc_loss_dv_equiv_per_burn_m_s": fb_loss * dv_disp / 6,
    "disposal_arc_loss_dv_equiv_total_m_s": fb_loss * dv_disp,
    "feep_vs_chem_ratio": dv_ed_coplanar / dv_disp,
}
p = dump("ch09_impulsive", out)
import json
print(json.dumps(out, indent=1))
