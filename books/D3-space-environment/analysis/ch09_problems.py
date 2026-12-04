#!/usr/bin/env python3
"""Numerical answers to the Chapter 9 problems (D3). Uses the same physics as
ch09_charging.py; reads its JSON output for the track-derived answers.
Run: python3 analysis/ch09_problems.py  (prints JSON; copy to NUMBERS_ch09.md)."""
import json, math
from pathlib import Path
import numpy as np
import ch09_charging as c

HERE = Path(__file__).resolve().parent
j = json.loads((HERE / "ch09_charging.out.json").read_text())
ans = {}
ans["P9.1_debye_night_mm"] = c.debye_m(1e10, 0.1) * 1e3
ans["P9.1_debye_day_mm"] = c.debye_m(1e12, 0.2) * 1e3
f = c.v_e_flux(0.15) / (c.v_e_flux(0.15) + 7600.0)
ans["P9.2_fraction"] = f
ans["P9.2_phi_struct_V"] = -f * 28.8
ans["P9.3_phi_H_sphere_V"] = -(0.2 / 2) * math.log(1.6735575e-27 / c.M_E)
ans["P9.4_auroral_min_per_orbit"] = j["9d_auroral"]["auroral_time_fraction"] * j["9f_derived"]["orbit_period_min"]
t = np.array([0.5, 1.0]); jp = np.array([j["9f_internal"]["0.5mm"]["J_peak_pA_cm2"], j["9f_internal"]["1.0mm"]["J_peak_pA_cm2"]])
ans["P9.5_thickness_peak_0p01_mm"] = float(np.interp(math.log(0.01), np.log(jp[::-1]), t[::-1]))
ans["P9.6_R_100cm2_ohm"] = 2e9 / 100.0
ans["P9.6_R_1cm2_ohm"] = 2e9 / 1.0
ans["P9.7_tau_s"] = c.EPS0 * 3.5 * 1e15 * 1e-2
ans["P9.8_Vmax_Te0p3_V"] = 75.0 / j["9c_array_float"]["fraction_Te0p3"]
ans["P9.9_Epen_1p5mm_MeV"] = j["9f_internal"]["1.5mm"]["E_pen_MeV"]
print(json.dumps(ans, indent=2))
(HERE / "ch09_problems.out.json").write_text(json.dumps(ans, indent=2))

# Numbers quoted in the Chapter 9 text that are simple derivations of the main run
der = {}
p140 = j["9a_plasma"]["F140"]
der["density_swing_F140_max_over_min"] = p140["ne_max_m3"] / p140["ne_min_m3"]
der["median_ratio_F200_over_F70"] = j["9a_plasma"]["F200"]["ne_median_m3"] / j["9a_plasma"]["F70"]["ne_median_m3"]
der["O_ion_thermal_speed_0p1eV_m_s"] = math.sqrt(2 * 0.1 * c.E_CH / c.M_ION)
der["mass_ratio_Oplus_to_e"] = c.M_ION / c.M_E
der["area_where_1e7_rule_equals_eq11_cm2"] = 2e9 / 1e7
der["array_closed_vs_numeric_pct"] = 100 * abs(j["9c_array_float"]["phi_struct_numeric_ratio0_V"] / j["9c_array_float"]["phi_struct_closed_form_V"] - 1)
try:
    c3 = json.loads((HERE / "ch03_trapped_spectra.out.json").read_text())
    der["ch03_AE8MAX_gt1p5MeV_orbit_avg_cm2_s"] = c3["AE8MAX_fluence_2yr"]["1.5"] / (2 * 365.25 * 86400)
    der["ch09_AE8MAX_gt1p4996MeV_orbit_avg_cm2_s"] = j["9f_internal"]["3.3mm"]["omni_flux_mean_cm2_s"]
except FileNotFoundError:
    pass
print(json.dumps(der, indent=2))
ans["derived_text"] = der
(HERE / "ch09_problems.out.json").write_text(json.dumps(ans, indent=2))
