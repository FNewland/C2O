#!/usr/bin/env python3
"""S6 Chapter 9 - clock drift, synchronisation interval and time-error budget.

Every number Chapter 9 quotes about drift, holdover, synchronisation and the
time-tag error budget of an imaging pass comes from this script.

    python3 books/S6-onboard-computers-fpgas/analysis/ch09_clock_budget.py

Writes results_ch09_clock.json next to this file (read by the Chapter 9
figure scripts) and prints a table. Stdlib + numpy + PyYAML only.

Inputs (configuration, read live):
  subsystems/obdh.yaml   clock_drift_ppm_nominal, clock_drift_sigma_ppm,
                         clock_drift_failure_ppm, clock_jump_event_threshold_s
  orbit.yaml             altitude_km, earth_radius_km
  subsystems/payload.yaml pixel_pitch_um, focal_length_mm
  manual/12_time_and_clocks.md  5 s SAFE_BOOT jump rule (section 7),
                         SID 4 time_since_sync limits 12 h / 24 h (section 4)
Assumptions (stated in NUMBERS_ch09.md and in the text):
  A9.1 ground time-correlation error 10 ms (one sigma-free bound)
  A9.2 GPS PPS error 1 us
  A9.3 software time-stamping latency uncertainty 1 ms
  A9.4 Earth rotation neglected in the along-track ground speed
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
MU = 398600.4418            # km^3/s^2, Earth GM (WGS-84)
DAY = 86400.0


def load(rel):
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


obdh = load("subsystems/obdh.yaml")
orbit = load("orbit.yaml")
pay = load("subsystems/payload.yaml")

ppm = float(obdh["clock_drift_ppm_nominal"])
sig = float(obdh["clock_drift_sigma_ppm"])
ppm_fail = float(obdh["clock_drift_failure_ppm"])
thr = float(obdh["clock_jump_event_threshold_s"])
h = float(orbit["altitude_km"])
Re = float(orbit["earth_radius_km"])
SAFE_BOOT_JUMP_S = 5.0          # manual 12 section 7
SYNC_YELLOW_H, SYNC_RED_H = 12.0, 24.0   # manual 12 section 4

A_CORR = 10e-3     # A9.1
A_PPS = 1e-6       # A9.2
A_STAMP = 1e-3     # A9.3
LSB = 1.0 / 2**16  # CUC 2-octet fine field (manual 12 section 3)

R = {}


def put(key, value, unit, note=""):
    R[key] = dict(value=value, unit=unit, note=note)


v_gnd_pre = math.sqrt(MU / (float(orbit["earth_radius_km"]) + float(orbit["altitude_km"]))) * \
    float(orbit["earth_radius_km"]) / (float(orbit["earth_radius_km"]) + float(orbit["altitude_km"]))
# ------------------------------------------------------------ drift rates
y = ppm * 1e-6
put("drift_nominal_s_per_day", y * DAY, "s/day", "12 ppm x 86 400 s")
put("drift_2sig_lo_s_per_day", (ppm - 2 * sig) * 1e-6 * DAY, "s/day")
put("drift_2sig_hi_s_per_day", (ppm + 2 * sig) * 1e-6 * DAY, "s/day")
put("drift_fail_s_per_day", ppm_fail * 1e-6 * DAY, "s/day")
put("ppm_2sig_hi", ppm + 2 * sig, "ppm")
put("fail_over_nominal", ppm_fail / ppm, "-")

# independent route: step the simulator's own rule obc += dt(1+ppm e-6)
t_obc = 0.0
for _ in range(86400):
    t_obc += 1.0 * (1.0 + y)
put("drift_nominal_stepped", t_obc - DAY, "s/day", "check: simulator rule stepped at 1 Hz")

# ------------------------------------------------ synchronisation intervals
put("t_to_1s_nominal_h", thr / y / 3600, "h", "1 s event threshold")
put("t_to_1s_2sig_hi_h", thr / ((ppm + 2 * sig) * 1e-6) / 3600, "h")
put("t_to_1s_2sig_lo_h", thr / ((ppm - 2 * sig) * 1e-6) / 3600, "h")
put("offset_8h_2sig_hi_s", (ppm + 2 * sig) * 1e-6 * 8 * 3600, "s", "sync once a shift, +2 sigma unit")
put("strip_early_km_1day", y * DAY * v_gnd_pre, "km", "time tag 1 day after correlation")
put("t_to_1s_fail_min", thr / (ppm_fail * 1e-6) / 60, "min")
put("offset_at_yellow_s", y * SYNC_YELLOW_H * 3600, "s", "drift at 12 h since sync")
put("offset_at_red_s", y * SYNC_RED_H * 3600, "s", "drift at 24 h since sync")
put("offset_3day_s", y * 3 * DAY, "s", "manual 12 sec 5 example: 3 s after 3 days")
put("offset_10min_s", y * 600, "s", "same clock ten minutes after a sync")
put("holdover_100ms_h", 0.1 / y / 3600, "h", "time to 100 ms at 12 ppm")
put("holdover_100ms_2sig_h", 0.1 / ((ppm + 2 * sig) * 1e-6) / 3600, "h")
put("t_safeboot_nominal_day", SAFE_BOOT_JUMP_S / y / DAY, "day",
    "free-run time before a resync jump exceeds 5 s")
put("t_safeboot_2sig_day", SAFE_BOOT_JUMP_S / ((ppm + 2 * sig) * 1e-6) / DAY, "day")
put("t_safeboot_fail_h", SAFE_BOOT_JUMP_S / (ppm_fail * 1e-6) / 3600, "h")

# drift-rate detection from two correlation points (Problem 9.7 basis)
dt_pts = 86400.0
sig_rate = math.sqrt(2) * A_CORR / dt_pts
put("rate_est_err_ppm_24h", sig_rate * 1e6, "ppm",
    "two points 24 h apart, each with 10 ms error, combined as sqrt(2)x10 ms")

# problems
put("p2_offset_3day_2sig_s", (ppm + 2 * sig) * 1e-6 * 3 * DAY, "s", "Problem 9.2")
o1, o2, dtp = 0.20, 2.45, 7200.0
put("p7_rate_ppm", (o2 - o1) / dtp * 1e6, "ppm", "Problem 9.7: offsets 0.20 s then 2.45 s, 2 h apart")
put("p7_rate_unc_ppm", math.sqrt(2) * A_CORR / dtp * 1e6, "ppm", "10 ms per correlation point")
put("p8_jump_years", 840499200 / (365.25 * DAY), "yr", "jump of first sync after reboot at T-0")

# ---------------------------------------------------- geometry for budget
r = Re + h
v_orb = math.sqrt(MU / r)
v_gnd = v_orb * Re / r
gsd_m = h * 1e3 * pay["pixel_pitch_um"] * 1e-6 / (pay["focal_length_mm"] * 1e-3)
put("v_orbit_km_s", v_orb, "km/s")
put("v_ground_km_s", v_gnd, "km/s", "sub-satellite point speed, Earth rotation neglected")
put("gsd_m", gsd_m, "m", "h x pitch / focal length")
put("t_per_gsd_ms", gsd_m / (v_gnd * 1e3) * 1e3, "ms", "clock error worth one GSD")
put("holdover_1gsd_s", gsd_m / (v_gnd * 1e3) / y, "s",
    "free-running time at 12 ppm to accumulate one GSD of timing error")
put("alongtrack_per_s_km", v_gnd, "km per s of clock error")

# slant range and one-way light time at 5 deg elevation (light-time term of a ground set)
el = math.radians(5.0)
rho = math.sqrt(r**2 - (Re * math.cos(el))**2) - Re * math.sin(el)
put("slant_range_5deg_km", rho, "km")
put("light_time_5deg_ms", rho / 299792.458 * 1e3, "ms")
put("light_time_zenith_ms", h / 299792.458 * 1e3, "ms")
# check of slant-range formula by law of cosines at the nadir angle
eta = math.asin(Re * math.cos(el) / r)
lam = math.pi / 2 - el - eta
rho2 = math.sqrt(Re**2 + r**2 - 2 * Re * r * math.cos(lam))
put("slant_range_check_km", rho2, "km", "law of cosines, independent")

# ------------------------------------------------ time-tag error budgets
def budget(name, ref_err, since_sync_s, stamp=A_STAMP, rate=y):
    drift = rate * since_sync_s
    q = LSB / 2
    terms = dict(reference=ref_err, drift=drift, quantisation=q, stamping=stamp)
    lin = sum(terms.values())
    rss = math.sqrt(sum(v * v for v in terms.values()))
    R[f"budget_{name}"] = dict(
        terms_s=terms, linear_s=lin, rss_s=rss,
        alongtrack_linear_m=lin * v_gnd * 1e3,
        alongtrack_rss_m=rss * v_gnd * 1e3,
        linear_in_gsd=lin * v_gnd * 1e3 / gsd_m,
        unit="s / m")


budget("gps_disciplined", A_PPS, 0.0)
budget("gps_holdover_10min", A_PPS, 600.0)
budget("ground_8h", A_CORR, 8 * 3600.0)
budget("ground_24h", A_CORR, 24 * 3600.0)
# ground post-correction: drift removed by a linear fit to two correlation
# points; residual = correlation error plus the rate-estimate error times the
# distance from the nearer point (worst case: midway, 12 h)
resid = A_CORR + sig_rate * 12 * 3600.0
budget("ground_postcorrected", resid, 0.0)
put("postcorr_residual_ms", resid * 1e3, "ms")

# ------------------------------------------------ offset timeline (figure)
# 3-day scenario stepped with the simulator rule: ground set at t=0 with a
# 10 ms residual, GPS sync at 30 h, fix lost at 42 h, ground resync at 66 h.
dt = 60.0
t = np.arange(0, 72 * 3600 + dt, dt)
off = np.zeros_like(t)
ref = np.empty(t.size, dtype=object)
o = A_CORR
for i, ti in enumerate(t):
    hh = ti / 3600
    if hh < 30:
        state = "GROUND"
    elif hh < 42:
        state = "GPS"
    elif hh < 66:
        state = "HOLDOVER"
    else:
        state = "GROUND"
    if i > 0:
        if state == "GPS":
            o = 0.0
        elif state == "GROUND" and t[i - 1] / 3600 < 66 <= hh:
            o = A_CORR
        else:
            o += dt * y
    off[i] = o
    ref[i] = state
put("timeline_offset_at_30h_s", float(off[t == 30 * 3600 - dt][0]), "s",
    "offset just before GPS sync")
put("timeline_offset_at_66h_s", float(off[t == 66 * 3600 - dt][0]), "s",
    "offset at end of 24 h holdover")

out = dict(results=R, timeline=dict(t_h=(t / 3600).tolist(), offset_s=off.tolist(),
                                    state=list(ref)))
(HERE / "results_ch09_clock.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

for k, v in R.items():
    if "terms_s" in v:
        tt = ", ".join(f"{a}={b*1e3:.4g} ms" for a, b in v["terms_s"].items())
        print(f"{k:32s} linear {v['linear_s']*1e3:9.4g} ms  rss {v['rss_s']*1e3:9.4g} ms  "
              f"along-track {v['alongtrack_linear_m']:9.4g} m ({v['linear_in_gsd']:.3g} GSD)  [{tt}]")
    else:
        print(f"{k:32s} {v['value']:.6g} {v['unit']}  {v['note']}")
