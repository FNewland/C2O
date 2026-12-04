#!/usr/bin/env python3
"""S5 Ch 9: execution errors and calibration for EOSAT-1 burns.

Inputs: thrust-vector misalignment 0.5 deg (3 sigma, X4 [EXTENSION/ASSUMPTION]); attitude-error abort
threshold 2.0 deg (prop.yaml abort.att_err_max_deg); minimum on-time 0.10 s (X4); thrust offset 5 mm.
Computes: out-of-plane dv and inclination/node errors for a 5.72 m/s disposal part and for the whole
34.32 m/s disposal (linear worst case and RSS of six independent burns, checked by Monte Carlo);
in-plane magnitude loss; impulse bits; thrust-scale-factor calibration accuracy from two OD solutions.
Run: python3 -I ch09_execution_error.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import MU, prop_cfg, r_prop, blowdown_state, dump

prop = prop_cfg()
r = r_prop(); v = math.sqrt(MU / r)
out = {}
mis3 = math.radians(0.5)
dv_part, n_parts = 5.72, 6
dvN3 = dv_part * math.sin(mis3)
di3 = dvN3 / v                       # worst case at the node crossing (cos u = 1)
out["misalignment"] = {"dvN_3sigma_per_part_m_s": dvN3,
                       "di_3sigma_per_part_deg": math.degrees(di3),
                       "dvN_total_linear_m_s": dvN3 * n_parts,
                       "dvN_total_rss_m_s": dvN3 * math.sqrt(n_parts),
                       "inplane_loss_fraction": 1 - math.cos(mis3),
                       "di_total_rss_deg": math.degrees(dvN3 * math.sqrt(n_parts) / v)}
# Monte Carlo check of the RSS: misalignment angle ~ N(0, 0.5/3 deg) per axis? Use a cone model:
# 3-sigma half-angle 0.5 deg as a 2-D Gaussian pointing error with per-axis sigma s; the normal
# component is one axis. Draw 200000 sets of six burns.
rng = np.random.default_rng(20261201)
s = mis3 / 3
ang = rng.normal(0.0, s, size=(200000, n_parts))
dvN_tot = np.abs((dv_part * np.sin(ang)).sum(axis=1))
out["misalignment"]["mc_dvN_total_3sigma_m_s"] = float(np.percentile(dvN_tot, 99.73))
out["misalignment"]["rss_check_3sigma_m_s"] = dvN3 * math.sqrt(n_parts)
# 2 deg attitude-error abort: worst error a burn can carry without aborting
a2 = math.radians(2.0)
out["abort_2deg"] = {"normal_fraction": math.sin(a2), "inplane_loss_fraction": 1 - math.cos(a2),
                     "dvN_on_5p72_m_s": dv_part * math.sin(a2),
                     "dvN_on_0p0294_mm_s": 29.4 * math.sin(a2)}
# impulse bit
t_min = 0.10
m_wet = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
_, _, f_eol = blowdown_state(prop, 0.0)
ib_bol = prop["thrust_bol_n"] * t_min
ib_eol = f_eol * t_min
out["impulse_bit"] = {"Ibit_bol_Ns": ib_bol, "dv_bol_mm_s": 1e3 * ib_bol / m_wet,
                      "Ibit_eol_Ns": ib_eol, "dv_eol_mm_s": 1e3 * ib_eol / prop["sc_dry_mass_kg"]}
# thrust offset torque at BOL
out["offset_torque_mNm"] = prop["thrust_bol_n"] * prop["thrust_offset_mm"] * 1e-3 * 1e3
# calibration: thrust scale factor from Delta a measured by two OD solutions
dv_cal = 0.85
da = 2 * r * dv_cal / v
sig_a = 5.0     # m, 1-sigma per OD solution [ASSUMPTION; Ch 7 computes the real value]
sig_da = math.sqrt(2) * sig_a
out["calibration"] = {"dv_m_s": dv_cal, "da_m": da, "sigma_a_m": sig_a,
                      "sigma_da_m": sig_da, "sigma_scale_pct": 100 * sig_da / da,
                      "sigma_dv_mm_s": 1e3 * v * sig_da / (2 * r)}
# per-burn magnitude error if uncalibrated thrust error of 5 % [ASSUMPTION] and time cut-off
out["uncalibrated"] = {"thrust_error_pct": 5.0, "dv_error_on_0p85_mm_s": 0.05 * 0.85 * 1e3,
                       "da_error_m": 0.05 * da}
out["table94"] = {"att_dvN_bound_mm_s": 1e3 * 0.85 * math.sin(a2),
                  "att_di_bound_deg": math.degrees(0.85 * math.sin(a2) / v),
                  "ibit_da_m": 2 * r / v * ib_bol / m_wet}
dump("ch09_execution_error", out)
print(json.dumps(out, indent=1))
