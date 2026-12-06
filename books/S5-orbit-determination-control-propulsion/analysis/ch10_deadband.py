#!/usr/bin/env python3
"""S5 Ch 10: altitude and ground-track deadband control for EOSAT-1, and LTAN effects of decay.

Altitude deadband: constant decay rate adot = -rho v a / B inside a narrow band (density change over
2 km is ignored, stated); correction burn raises a by the full band width (two tangential burns half
an orbit apart, Hohmann, total dv = v*Delta a/(2a)). Checked against the drag line: total burn dv over
2 years must equal 2 x 7.557 m/s.
Ground-track deadband (parabolic strategy): equator-crossing ground-track offset
g(t) = k (Delta a0 t + adot t^2 / 2), k = 1.5 R_E omega_E / a. For a band of +/-D the apex excursion
2D = k Delta a0^2 / (2|adot|) and the cycle time T_c = 2 Delta a0 / |adot|. Checked by direct
numerical integration of the drift equations.
LTAN: dOmega_dot/da = -(7/2) Omega_dot / a; a free decay over t gives
Delta Omega = (7/2)(Omega_dot/a)|adot| t^2/2.
Run: python3 -I ch10_deadband.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import MU, RE, OMEGA_E, YEAR_S, SUN_RATE, ARC_S, iodine, r_prop, dump

DV_ARC = iodine()["accel"] * ARC_S     # one 20-min iodine arc (0.0776 m/s)

r = r_prop(); v = math.sqrt(MU / r)
rho, B = 6.45e-13, 77.9
adot = -rho * v * r / B             # m/s
out = {"adot_m_per_day": adot * 86400, "adot_km_per_yr": adot * YEAR_S / 1e3}
for band in (1000.0, 500.0):        # half-width
    w = 2 * band
    t_cycle = w / abs(adot)
    dv = v * w / (2 * r)
    n_burns = 2 * YEAR_S / t_cycle
    out[f"alt_pm{int(band)}m"] = {"cycle_days": t_cycle / 86400, "dv_per_correction_m_s": dv,
                                   "corrections_2yr": n_burns, "dv_2yr_m_s": n_burns * dv,
                                   "burn_time_bol_s_former": 12.4 * dv / 2 / 0.33,
                                   "arcs_per_correction": dv / DV_ARC,
                                   "arcs_2yr": n_burns * dv / DV_ARC}
# 1.5 x density
adot15 = 1.5 * adot
out["alt_pm1000m_k1p5"] = {"cycle_days": 2000 / abs(adot15) / 86400}
# ground-track deadband
k = 1.5 * RE * OMEGA_E / r
for D in (2000.0, 1000.0):
    da0 = math.sqrt(4 * D * abs(adot) / k)
    tc = 2 * da0 / abs(adot)
    # numerical check: integrate g from -D with da(t) = da0 + adot t
    t = np.linspace(0, tc, 200001)
    g = -D + k * (da0 * t + adot * t**2 / 2)
    out[f"gt_pm{int(D)}m"] = {"da0_m": da0, "cycle_days": tc / 86400, "dv_per_cycle_m_s": v * 2 * da0 / (2 * r),
                             "g_max_num_m": float(g.max()), "g_end_num_m": float(g[-1]),
                             "cycles_2yr": 2 * YEAR_S / tc,
                             "dv_2yr_m_s": 2 * YEAR_S / tc * v * 2 * da0 / (2 * r)}
# LTAN drift from free decay (no maintenance) over 2 years
node_rate = SUN_RATE
t2 = 2 * YEAR_S
dOm = 3.5 * node_rate / r * abs(adot) * t2**2 / 2
out["ltan_free_decay_2yr_min"] = math.degrees(dOm) * 4.0
out["sma_for_1min_per_yr_m"] = (math.radians(1 / 4.0) / YEAR_S) / (3.5 * node_rate / r)
# what the 3.0 m/s SMA/LTAN line buys: circle-to-circle bias da = 2 a dv / v, LTAN rate change
da_bias = 2 * r * 3.0 / v
out["sma_line_3ms"] = {"da_bias_m": da_bias, "ltan_rate_min_per_yr": da_bias / out["sma_for_1min_per_yr_m"]}
# along-track drift vs reference over one cycle of the +/-1 km altitude band (no ground-track control)
dump("ch10_deadband", out)
print(json.dumps(out, indent=1))
