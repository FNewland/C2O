#!/usr/bin/env python3
"""S5 Ch 10: EOSAT-1 Delta-v budget, line by line, with capability and propellant check.

Lines from prop.yaml (drag make-up recomputed from its density and B); margin roll-up in the order
prop.yaml uses (5 % on the deterministic subtotal, 10 % reserve on the sum). Capability by the mean-Isp
rocket equation and by the integrated blowdown (H2). Propellant check burn by burn in mission order with
the blowdown model. Effect of the arm interlock prop_min_g (5 g floor) on usable capability.
Run: python3 -I ch10_budget.py
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import MU, RE, G0, YEAR_S, prop_cfg, r_prop, blowdown_state, spend, dump

prop = prop_cfg()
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
       "total": total, "cap_mean_isp": cap_mean, "cap_blowdown": cap_bd,
       "cap_blowdown_5g_floor": cap_floor, "floor_loss_m_s": cap_bd - cap_floor,
       "margin_mean": cap_mean - total, "margin_mean_pct": 100 * (cap_mean - total) / total,
       "margin_bd": cap_bd - total, "margin_bd_pct": 100 * (cap_bd - total) / total,
       "margin_floor": cap_floor - total,
       "factor": 1.05 * 1.10, "disposal_reserve_policy": dv_disp * 1.10,
       "isp_mean": isp_m}
# propellant check in mission order
active = (sub - dv_disp) * 1.05 * 1.10
m_a, t_a = spend(prop, m_p0, active, dt=0.02)
p_a, _, _ = blowdown_state(prop, m_a)
m_d, t_d = spend(prop, m_a, dv_disp, dt=0.02)
p_d, _, _ = blowdown_state(prop, m_d)
m_dm, _ = spend(prop, m_d, dv_disp * (1.05 * 1.10 - 1), dt=0.02)
out["propellant_check"] = {"active_dv_with_margins": active, "active_used_kg": m_p0 - m_a,
                           "p_after_active_bar": p_a, "disposal_used_kg": m_a - m_d,
                           "left_after_disposal_kg": m_d, "p_after_disposal_bar": p_d,
                           "left_after_disposal_margins_kg": m_dm,
                           "disposal_margin_share_m_s": dv_disp * (1.05 * 1.10 - 1)}
# propellant volume/ullage
vol_p = m_p0 / prop["propellant_density_kg_m3"] * 1e6
out["tank"] = {"prop_volume_cm3": vol_p, "ullage_cm3": prop["tank_volume_cm3"] - vol_p}
dump("ch10_budget", out)
print(json.dumps(out, indent=1))
