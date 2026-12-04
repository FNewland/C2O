#!/usr/bin/env python3
"""S5 Ch 3 problem answers (numerical parts). Run: python3 -I ch03_problems.py"""
import json, math, sys
from pathlib import Path
from scipy.optimize import brentq
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402
import ch03_forces as Fz  # noqa: E402
from ch03_j2_rates import j2_rates, DEG_DAY  # noqa: E402

out = {}
# P3.1 node rate, 600 km circular, i = 97.0 deg (a = R_E + 600)
n, node, argp, mdot = j2_rates(A.RE + 600.0, 0.0, math.radians(97.0))
out["p1_node_deg_day"] = node * DEG_DAY
# P3.2 critical inclination
out["p2_crit_deg"] = [math.degrees(math.acos(math.sqrt(0.2))), 180 - math.degrees(math.acos(math.sqrt(0.2)))]
# P3.3 drag decay per orbit at the design density (prop.yaml convention r = R_E + 513 km)
a = A.RE + 513.0; v = math.sqrt(A.MU / a) * 1e3
aD = 6.45e-13 * v**2 / (2 * 77.9)
T = 2 * math.pi * math.sqrt(a**3 / A.MU)
out["p3_da_per_orbit_m"] = -2 * aD * a * 1e3 / v * T
out["p3_closed_alt_form_m"] = -2 * math.pi * 6.45e-13 * (a * 1e3) ** 2 / 77.9
# P3.4 drag = SRP crossover altitude, F10.7 = 140, global-mean NRLMSIS 2.1
try:
    import ch03_density as D
    def f(h, B, am_srp):
        r = A.RE + h; vv = math.sqrt(A.MU / r) * 1e3
        return D.global_mean_density([h], 140.0)[0] * vv**2 / (2 * B) - Fz.P_SUN_1AU * 1.5 * am_srp
    out["p4_crossover_eosat_km"] = brentq(f, 300, 1200, args=(77.9, 0.34 / 12.4))
    # same spacecraft with a 2.0 m^2 sail (X7, 0.25 kg) facing the flow and the Sun, C_R 1.5
    m_s = 12.65; A_d = 12.0 / (2.2 * 77.9) + 2.0
    out["p4_crossover_sail_km"] = brentq(f, 300, 1500, args=(m_s / (2.2 * A_d), (0.34 + 2.0) / m_s))
except ImportError:
    out["p4_note"] = "pymsis missing"
# P3.5 frozen eccentricity
fz = json.loads((HERE / "ch04_frozen.json").read_text())
out["p5_e_frozen"] = fz["e_frozen_kepler"]
# P3.7 along-track error from a 20 % density error after 1 and 3 days
fe = json.loads((HERE / "ch03_force_model_errors.json").read_text())
out["p7_20pc_1d_m"] = 0.2 * fe["omit_drag_1d_norm_m"]; out["p7_20pc_3d_m"] = 0.2 * fe["omit_drag_3d_norm_m"]
# P3.8 node-rate sensitivity to 1 km of a, LTAN per year
j = json.loads((HERE / "ch03_j2_rates.json").read_text())
out["p8_dnode_da_deg_day_per_km"] = j["dnode_da_deg_day_per_km"]
out["p8_ltan_min_per_yr_per_km"] = j["dnode_da_deg_day_per_km"] * 365.25 * 4
# Text values for section 3.3.1 and Figure 3.1
a_k = A.a_kepler(15.24); vk = math.sqrt(A.MU / a_k)
along = A.OMEGA_E * a_k * math.cos(math.radians(97.39))           # km/s, (w x r).v_hat for a circular orbit
out["corot_alongtrack_km_s"] = along
out["corot_rel_speed_increase_pct"] = -along / vk * 100
out["corot_drag_increase_pct"] = ((1 - along / vk) ** 2 - 1) * 100
out["corot_crosstrack_max_km_s"] = A.OMEGA_E * a_k * abs(math.sin(math.radians(97.39)))
try:
    def g(h, f107):
        r = A.RE + h; vv = math.sqrt(A.MU / r) * 1e3
        return D.global_mean_density([h], f107)[0] * vv**2 / (2 * 77.9) - Fz.P_SUN_1AU * 1.5 * 0.34 / 12.4
    out["drag_eq_srp_f70_km"] = brentq(g, 300, 1200, args=(70.0,))
    out["drag_eq_srp_f200_km"] = brentq(g, 300, 1200, args=(200.0,))
    r8 = A.RE + 800.0; v8 = math.sqrt(A.MU / r8) * 1e3
    out["drag_800km_f140_m_s2"] = D.global_mean_density([800.0], 140.0)[0] * v8**2 / (2 * 77.9)
except NameError:
    pass
print(json.dumps(out, indent=2)); (HERE / "ch03_problems.json").write_text(json.dumps(out, indent=2))
