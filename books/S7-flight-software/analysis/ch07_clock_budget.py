#!/usr/bin/env python3
"""Ch. 7 -- on-board time: drift budget, CUC, correlation, leap seconds, S11 firing.

WE7.1  Drift budget from obdh.yaml (nominal, +3 sigma, failed oscillator); time to reach
       a threshold; holdover duration before an error bound. Check: H3a-H3d of NUMBERS.md
       and the obdh.yaml comment (~1 s/day).
WE7.2  CUC resolution, roll-over date, P-field octet of the EOSAT-1 CUC (CCSDS 301.0-B-4
       3.2: extension flag, time-code id, coarse octets - 1, fine octets). Check: closed form.
7.3/7.4 Correlation error budget for a TM(9,2) time report read on the ground: light time at
       nadir and 5 deg elevation, CUC quantisation, TM frame buffering at each rung.
7.4    Leap seconds since the J2000 wire epoch (IERS Bulletin C file, verified 2026-12-01);
       offset of 2000-01-01T12:00:00 UTC from J2000.0 (TT).
WE7.3  Firing offset of a time-tagged command after a missed NOM-008: closed form, and a
       second route that drives the simulator's own TCScheduler (sim/.../tc_scheduler.py)
       with the obdh_basic clock law (obc += dt (1 + ppm 1e-6)) tick by tick.
7.6.2  Clock steps and the scheduler: forward step of +5 s and back step of -5 s with
       three commands queued; order of release when several fall due in one tick.

Run: python3 ch07_clock_budget.py -> ch07_clock_budget.json
"""
from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timedelta
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
sys.path.insert(0, str(REPO / "sim/packages/smo-common/src"))
sys.path.insert(0, str(REPO / "sim/packages/smo-simulator/src"))


def load(rel):
    return yaml.safe_load((CFG / rel).read_text(encoding="utf-8"))


obdh = load("subsystems/obdh.yaml")
mission = load("mission.yaml")
rfsim = load("rfsim.yaml")
ttc = load("subsystems/ttc.yaml")
R: dict = {}

ppm, sig, fail = (obdh["clock_drift_ppm_nominal"], obdh["clock_drift_sigma_ppm"],
                  obdh["clock_drift_failure_ppm"])
DAY = 86400.0
# ------------------------------------------------------------------ WE7.1
d_nom, d_3s, d_fail = ppm * 1e-6 * DAY, (ppm + 3 * sig) * 1e-6 * DAY, fail * 1e-6 * DAY
d_low3 = max(0.0, ppm - 3 * sig) * 1e-6 * DAY


def t_to(eps_s, p):
    return eps_s / (p * 1e-6)


R["we71"] = {
    "drift_nom_s_per_day": round(d_nom, 3), "drift_3sigma_s_per_day": round(d_3s, 3),
    "drift_minus3sigma_s_per_day": round(d_low3, 3), "drift_fail_s_per_day": round(d_fail, 1),
    "ppm_3sigma": ppm + 3 * sig,
    "t_1s_nom_h": round(t_to(1.0, ppm) / 3600, 1), "t_1s_3s_h": round(t_to(1.0, ppm + 3 * sig) / 3600, 2),
    "t_1s_fail_min": round(t_to(1.0, fail) / 60, 1),
    "t_0p1s_nom_h": round(t_to(0.1, ppm) / 3600, 2), "t_0p1s_3s_h": round(t_to(0.1, ppm + 3 * sig) / 3600, 2),
    "t_10ms_3s_min": round(t_to(0.01, ppm + 3 * sig) / 60, 1),
    "week_error_nom_s": round(7 * d_nom, 2), "week_error_3s_s": round(7 * d_3s, 2),
    "jump_event_threshold_s": obdh["clock_jump_event_threshold_s"],
    "check_H3a": abs(round(d_nom, 3) - 1.037) < 1e-9, "check_H3b": abs(round(d_3s, 3) - 2.074) < 1e-9,
}

# ------------------------------------------------------------------ WE7.2 CUC
res = 1.0 / 65536
epoch = datetime.fromisoformat(mission["time_epoch"])
roll = epoch + timedelta(seconds=2**32)
pfield = (0 << 7) | (0b010 << 4) | ((4 - 1) << 2) | 2           # level 2, 4 coarse, 2 fine
pfield_l1 = (0 << 7) | (0b001 << 4) | ((4 - 1) << 2) | 2        # level 1 (1958 TAI epoch)
R["we72"] = {"resolution_us": round(res * 1e6, 3), "rollover": roll.strftime("%Y-%m-%d"),
             "rollover_years": round(2**32 / (365.25 * DAY), 2),
             "pfield_level2_hex": f"0x{pfield:02X}", "pfield_level1_hex": f"0x{pfield_l1:02X}",
             "coarse_2023": None,
             "fine_bits": 16, "coarse_bits": 32,
             "fine_res_3octets_ns": round(1e9 / 2**24, 1)}
# CUC of an example instant, by the simulator's own converter and by hand
from smo_common.protocol import ecss_packet as ep  # noqa: E402
ep.set_time_epoch(mission["time_epoch"])
t_ex = datetime(2027, 3, 15, 9, 30, 0, 250000)
c_sim = ep.CucTime.from_datetime(t_ex)
secs = (t_ex - epoch).total_seconds()
R["we72"]["example_utc"] = t_ex.isoformat()
R["we72"]["example_coarse"] = int(secs // 1)
R["we72"]["example_fine"] = int(round((secs % 1) * 65536))
R["we72"]["example_hex"] = c_sim.pack().hex(" ").upper()
R["we72"]["example_sim_agrees"] = (c_sim.coarse, c_sim.fine) == (int(secs // 1), int(round((secs % 1) * 65536)))

# ------------------------------------------------------------------ correlation budget
C = 299_792_458.0
RE = 6378.137e3
h = mission["orbit"]["altitude_km"] * 1e3


def slant(el):
    e = math.radians(el)
    return -RE * math.sin(e) + math.sqrt((RE * math.sin(e)) ** 2 + h * h + 2 * RE * h)


FL = rfsim["ccsds"]["tm_frame_length"]
CADU = 4 + (FL // 223) * 255
tiers = {t["name"]: t["bps"] for t in ttc["tm_rate_tiers"]}
R["corr"] = {
    "light_nadir_ms": round(h / C * 1e3, 3), "light_5deg_ms": round(slant(5) / C * 1e3, 3),
    "slant_5deg_km": round(slant(5) / 1e3, 1),
    "light_variation_ms": round((slant(5) - h) / C * 1e3, 3),
    "cuc_quant_us": round(res * 1e6, 3),
    "frame_period_s": {k: round(CADU * 8 / v, 4) for k, v in tiers.items()},
    "sid4_interval_s": 8.0,
}
# ------------------------------------------------------------------ leap seconds
# IERS Bulletin C Leap_Second.dat (updated through Bulletin 72, July 2026; expires 28 June 2027):
LEAPS = [(datetime(1999, 1, 1), 32), (datetime(2006, 1, 1), 33), (datetime(2009, 1, 1), 34),
         (datetime(2012, 7, 1), 35), (datetime(2015, 7, 1), 36), (datetime(2017, 1, 1), 37)]


def tai_utc(t):
    v = LEAPS[0][1]
    for d, n in LEAPS:
        if t >= d:
            v = n
    return v


t_now = datetime(2026, 12, 1)
R["leap"] = {"tai_utc_at_epoch": tai_utc(epoch), "tai_utc_now": tai_utc(t_now),
             "leaps_since_epoch": tai_utc(t_now) - tai_utc(epoch),
             "j2000_tt_minus_epoch_utc_s": round(32.184 + tai_utc(epoch), 3),
             "j2000_tt_in_utc": (datetime(2000, 1, 1, 12) - timedelta(seconds=32.184 + tai_utc(epoch))).isoformat(),
             "si_seconds_epoch_to_now_minus_naive": tai_utc(t_now) - tai_utc(epoch)}

# ------------------------------------------------------------------ WE7.3 missed NOM-008
days = 3
offset_cf = days * d_3s       # clock fast by this much at execution -> fires early
from smo_simulator.tc_scheduler import TCScheduler  # noqa: E402
from smo_common.protocol.ecss_packet import build_tc_packet  # noqa: E402

T0 = 849_312_000.0            # ground-time CUC at the correlation pass (example, 2026-12-01 ~)
sched = TCScheduler()
p_ppm = ppm + 3 * sig
plan_t = T0 + days * DAY      # ground plans activity for this true time; correlation exact at T0
tag = int(plan_t)             # MCS converts with the correlation taken at T0 (offset 0 then)
sched.insert(tag, build_tc_packet(1, 8, 1, bytes([28, 0, 7, 0, 100])))
# drive tick by tick near the end only (exact clock law, closed form up to there)
t_true = plan_t - 20.0
obc = T0 + (t_true - T0) * (1 + p_ppm * 1e-6)
fired_true = None
while t_true < plan_t + 20:
    t_true += 1.0
    obc += 1.0 * (1 + p_ppm * 1e-6)
    if sched.tick(int(obc)) and fired_true is None:
        fired_true = t_true
R["we73"] = {"days": days, "ppm": p_ppm, "offset_closed_form_s": round(offset_cf, 2),
             "fires_early_by_s_sim": round(plan_t - fired_true, 2),
             "tick_quantisation_s": 1.0,
             "agree_within_tick": abs((plan_t - fired_true) - offset_cf) <= 1.0}
# what the tag would be if computed from J2000 while the clock reads ~0 after a reboot
R["we73"]["reboot_clock_years_until_fire"] = round(tag / (365.25 * DAY), 2)

# ------------------------------------------------------------------ 7.6.2 clock steps
def step_case(step):
    s = TCScheduler()
    base = 1000
    ids = {}
    for name, dt in (("C", 4), ("A", 2), ("B", 3)):        # inserted out of time order
        ids[s.insert(base + dt, build_tc_packet(1, 17, 1, b"", seq_count=ord(name)))] = name
    clock = float(base)
    log = []
    for k in range(12):
        clock += 1.0
        if k == 0:
            clock += step
        due = s.tick(int(clock))
        for pkt in due:
            log.append((k + 1, chr(pkt[3])))   # seq count low octet = name
    return log


R["steps"] = {"forward_5s": step_case(+5.0), "back_5s": step_case(-5.0), "none": step_case(0.0)}
R["s11_capacity_config"] = load("mcs/pus_services.yaml")["services"]["s11"]["max_commands"]
s = TCScheduler()
for k in range(300):
    s.insert(2000 + k, build_tc_packet(1, 17, 1, b"", seq_count=k))
R["s11_accepted_of_300"] = s.get_status()["count"]

# problems and text numbers
orbit_s = 94.49 * 60   # O1 NUMBER_LOG orbital period
fp_low = CADU * 8 / tiers["LOW"]
t_ob = 858_375_000.250                     # CUC in the report (WE7.2 example instant)
t_rx = t_ob - 0.850                        # ground UTC of reception, as CUC seconds (example)
tau = slant(5) / C
d_lo, d_hi = fp_low, 2 * fp_low            # frame transmission, plus up to one frame of queueing
off_lo = t_ob - (t_rx - tau - d_lo)
off_hi = t_ob - (t_rx - tau - d_hi)
aux = "OBC clock set by ground (S9,128): jump +12.345s, time_ref=GROUND"
MU = 3.986004418e14
r = RE + h
v_orb = math.sqrt(MU / r)
v_gt = v_orb * RE / r
R["text"] = {"v_orbit_km_s": round(v_orb / 1e3, 3), "v_groundtrack_km_s": round(v_gt / 1e3, 3),
             "epoch_label_error_km": round(R["leap"]["j2000_tt_minus_epoch_utc_s"] * v_orb / 1e3, 0),
             "geoloc_0p1s_m": round(0.1 * v_gt, 0),
             "shift_8h_3s_s": round(8 * 3600 * (ppm + 3 * sig) * 1e-6, 3),
             "holdover_orbit_3s_s": round(orbit_s * (ppm + 3 * sig) * 1e-6, 3),
             "slew_100ppm_1s_h": round(1.0 / 100e-6 / 3600, 2),
             "gps_minus_tai_s": -19}
R["prob"] = {"rtc_3orbits_24ppm_s": round(3 * orbit_s * 24e-6, 3),
             "corr_offset_lo_s": round(off_lo, 3), "corr_offset_hi_s": round(off_hi, 3),
             "corr_offset_mid_s": round((off_lo + off_hi) / 2, 3),
             "corr_half_width_s": round((off_hi - off_lo) / 2, 3),
             "clock_event_aux_len": len(aux), "clock_event_octets": 6 + 9 + 2 + 1 + 4 + 1 + len(aux) + 2,
             "step_back_due3_exec_after_step_s": 3 + 5,
             "fp_low_s": round(fp_low, 4), "fp_safe_s": round(CADU * 8 / tiers["SAFE"], 3),
             "min_of_n_reports_note": "queueing term shrinks towards 0 as min over many reports"}
(HERE / "ch07_clock_budget.json").write_text(json.dumps(R, indent=2, default=str), encoding="utf-8")
print(json.dumps(R, indent=1, default=str))
