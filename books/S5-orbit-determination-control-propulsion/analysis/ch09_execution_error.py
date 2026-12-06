#!/usr/bin/env python3
"""S5 Ch 9: execution errors and calibration for EOSAT-1 firing arcs (iodine baseline).

Inputs: thrust-vector accuracy < 1 deg (NPT30-I2-1U datasheet), taken here as a 3-sigma bound
(X4 [EXTENSION/ASSUMPTION]); attitude-error abort threshold 2.0 deg (prop.yaml abort.att_err_max_deg);
thrust offset 5 mm (prop.yaml); one 20-min arc = 0.0776 m/s (ch09_common.iodine()); disposal flown as
459 arcs (ch09_impulsive_out.json). The on-board model integrates the arc at sub-steps of at most 1 s
and ends it on accumulated delta-v (dv cut-off) or on the timer.
Computes: out-of-plane dv and inclination error for one arc and for the whole disposal (linear worst
case for a fixed bias, RSS for independent draws, checked by Monte Carlo); in-plane loss; cut-off
resolution; offset torque and momentum per arc; thrust-scale-factor calibration from two OD
solutions around one arc and around the 13 arcs of the commissioning line.
Former-baseline values (0.33 N, 0.10 s minimum on-time, 0.5 deg misalignment) are kept in
'former' for the comparison in the text; they come from ch09_common.FORMER_MONOPROP.
Run: python3 -I ch09_execution_error.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import MU, ARC_S, r_prop, former_prop, iodine, blowdown_state, dump

HERE = Path(__file__).resolve().parent
io = iodine()
r = r_prop(); v = math.sqrt(MU / r)
imp = json.loads((HERE / "ch09_impulsive_out.json").read_text())
dv_arc = io["accel"] * ARC_S
n_disp = imp["disposal_arcs"]["arcs"]
dv_disp = imp["disposal_arcs"]["dv_tracked_m_s"]
out = {"dv_arc_m_s": dv_arc}
mis3 = math.radians(1.0)
out["misalignment"] = {"bound_3sigma_deg": 1.0,
                       "dvN_per_arc_mm_s": 1e3 * dv_arc * math.sin(mis3),
                       "di_per_arc_deg": math.degrees(dv_arc * math.sin(mis3) / v),
                       "dvN_disposal_linear_m_s": dv_disp * math.sin(mis3),
                       "di_disposal_linear_deg": math.degrees(dv_disp * math.sin(mis3) / v),
                       "dvN_disposal_rss_m_s": dv_arc * math.sin(mis3) * math.sqrt(n_disp),
                       "inplane_loss_fraction": 1 - math.cos(mis3),
                       "inplane_loss_disposal_mm_s": 1e3 * dv_disp * (1 - math.cos(mis3))}
rng = np.random.default_rng(20261204)
n_int = int(round(n_disp))
tot = np.empty(20000)
for k in range(tot.size):
    ang = rng.normal(0.0, mis3 / 3, size=n_int)
    tot[k] = abs((dv_arc * np.sin(ang)).sum())
out["misalignment"]["mc_dvN_disposal_3sigma_m_s"] = float(np.percentile(tot, 99.73))
out["misalignment"]["rss_3sigma_check_m_s"] = dv_arc * math.sin(mis3) * math.sqrt(n_int)
a2 = math.radians(2.0)
out["abort_2deg"] = {"normal_fraction": math.sin(a2), "inplane_loss_fraction": 1 - math.cos(a2),
                     "dvN_per_arc_mm_s": 1e3 * dv_arc * math.sin(a2),
                     "di_per_arc_deg": math.degrees(dv_arc * math.sin(a2) / v),
                     "inplane_loss_per_arc_mm_s": 1e3 * dv_arc * (1 - math.cos(a2))}
# cut-off resolution: one 1 s sub-step of thrust
out["cutoff"] = {"dv_per_s_mm_s": 1e3 * io["accel"], "da_per_s_m": 2 * r / v * io["accel"]}
# offset torque and momentum per arc
tq = io["F"] * io["offset_m"]
out["offset"] = {"torque_uNm": tq * 1e6, "momentum_per_arc_mNms": tq * ARC_S * 1e3,
                 "wheel_capacity_mNms": 30.0, "fraction_of_wheel": tq * ARC_S * 1e3 / 30.0}
# calibration from two OD solutions (5 m 1-sigma each on mean a) [ASSUMPTION]
sig_a = 5.0
sig_da = math.sqrt(2) * sig_a
cal = {}
for name, n_arcs in (("one_arc", 1), ("commissioning_13_arcs", 13)):
    dv = n_arcs * dv_arc
    da = 2 * r * dv / v
    cal[name] = {"arcs": n_arcs, "dv_m_s": dv, "da_m": da, "sigma_da_m": sig_da,
                 "sigma_scale_pct": 100 * sig_da / da}
out["calibration"] = cal
out["uncalibrated"] = {"thrust_error_pct": 5.0, "dv_error_per_arc_mm_s": 0.05 * dv_arc * 1e3,
                       "da_error_per_arc_m": 0.05 * 2 * r * dv_arc / v,
                       "disposal_shortfall_m_s": 0.05 * dv_disp,
                       "disposal_extra_arcs": 0.05 * n_disp}
# ---- former baseline (monopropellant), kept for the comparison in the text
fp = former_prop()
m_wet = fp["sc_dry_mass_kg"] + fp["propellant_mass_kg"]
_, _, f_eol = blowdown_state(fp, 0.0)
out["former"] = {"Ibit_bol_Ns": fp["thrust_bol_n"] * 0.10,
                 "dv_bit_bol_mm_s": 1e3 * fp["thrust_bol_n"] * 0.10 / m_wet,
                 "dv_bit_eol_mm_s": 1e3 * f_eol * 0.10 / fp["sc_dry_mass_kg"],
                 "offset_torque_mNm": fp["thrust_bol_n"] * fp["thrust_offset_mm"],
                 "dvN_3sigma_per_5p72_part_m_s": 5.72 * math.sin(math.radians(0.5)),
                 "dvN_total_linear_6_parts_m_s": 6 * 5.72 * math.sin(math.radians(0.5))}
dump("ch09_execution_error", out)
print(json.dumps(out, indent=1))
