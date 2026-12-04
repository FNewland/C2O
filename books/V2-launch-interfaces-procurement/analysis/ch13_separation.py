#!/usr/bin/env python3
"""V2 Chapter 13 -- separation, first contact and hand-over to operations.

Computes every number of Chapter 13 and writes them to ch13_results.json:

  A  Relative motion after separation (Clohessy-Wiltshire), checked against a
     numerical two-body integration: ranges at the CDS timers, one-orbit
     recontact for a radial separation, along-track drift and period change.
  B  Along-track error growth when the launcher's state vector is used for
     the CubeSat, and the resulting AOS timing and antenna pointing errors
     at the LEOP stations (Iqaluit 9.0 m, Troll 7.3 m dishes).
  C  First passes after a separation at orbit.yaml t0_epoch for the
     configured timer (first RF 31.67 min) and the X8 timer (45.0 min), and a
     sweep over separation times across one day to give the cost of X8.
  D  Energy in the first hours: stowed tumbling balance (H3), attitude cases,
     wings deployed while still tumbling, SoC at first contact.
  E  Doppler identification of two objects released 1.5 m/s apart.
  F  Separation-state SoC needed to survive a missed first contact (feeds the
     Chapter 12 recharge threshold).

Inputs are read from sim/configs/eosat1/. Assumptions are tagged.
Standalone (stdlib + numpy + scipy + sgp4 + PyYAML); no sim/ import.
The pass sweep is cross-checked by running the simulator's own propagator
(smo_common, GPL) as a separate process when it is importable.
"""
import json
import math
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml
from scipy.integrate import solve_ivp
from sgp4.api import Satrec, jday

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


orbit = load("orbit.yaml")
eps = load("subsystems/eps.yaml")
ttc = load("subsystems/ttc.yaml")
sim = load("simulation.yaml")
gsp = load("planning/ground_stations.yaml")

MU = 398600.4418e9
RE_EQ = 6378.137e3
F_WGS = 1 / 298.257223563
C = 299792458.0
OMEGA_E = 7.2921150e-5

R = {}


def rec(key, value, unit, note=""):
    R[key] = {"value": value, "unit": unit, "note": note}


# ------------------------------------------------------------------ orbit basics
n_rev_day = float(orbit["tle_line2"][52:63])
n = 2 * math.pi * n_rev_day / 86400.0
a = (MU / n ** 2) ** (1 / 3)
v = math.sqrt(MU / a)
T = 2 * math.pi / n
rec("A.a", round(a / 1e3, 1), "km", "Kepler from TLE mean motion")
rec("A.v", round(v, 1), "m/s", "circular speed sqrt(mu/a)")
rec("A.T", round(T / 60, 2), "min", "2 pi / n")

V_SEP = 1.5   # [ASSUMPTION A5] dispenser ejection speed, EXOpod Nova band 1.2-2.4 m/s


def cw_pos(t, dv_vec):
    """CW position (x radial, y along, z cross) at time t for impulse dv=(dx,dy,dz) at t=0."""
    dx, dy, dz = dv_vec
    s, c = math.sin(n * t), math.cos(n * t)
    x = dx / n * s + 2 * dy / n * (1 - c)
    y = 2 * dx / n * (c - 1) + dy / n * (4 * s - 3 * n * t)
    z = dz / n * s
    return np.array([x, y, z])


def twobody_rel(times, dv_vec):
    """Relative position in the reference LVLH frame from two two-body integrations."""
    r0 = np.array([a, 0.0, 0.0])
    v0 = np.array([0.0, v, 0.0])

    def f(_, y):
        r = y[:3]
        return np.concatenate([y[3:], -MU * r / np.linalg.norm(r) ** 3])

    tmax = max(times)
    sc = solve_ivp(f, (0, tmax), np.concatenate([r0, v0]), t_eval=times, rtol=1e-12, atol=1e-6)
    sd = solve_ivp(f, (0, tmax), np.concatenate([r0, v0 + np.array(dv_vec)]), t_eval=times,
                   rtol=1e-12, atol=1e-6)
    out = []
    for k in range(len(times)):
        rc, vc = sc.y[:3, k], sc.y[3:, k]
        dr = sd.y[:3, k] - rc
        xh = rc / np.linalg.norm(rc)
        zh = np.cross(rc, vc)
        zh /= np.linalg.norm(zh)
        yh = np.cross(zh, xh)
        out.append([dr @ xh, dr @ yh, dr @ zh])
    return np.array(out)


AX = {"along": (0, V_SEP, 0), "radial": (V_SEP, 0, 0), "cross": (0, 0, V_SEP)}
for t_min in (30.0, 45.0):
    for name, dv in AX.items():
        d_cw = float(np.linalg.norm(cw_pos(t_min * 60, dv)))
        d_2b = float(np.linalg.norm(twobody_rel([t_min * 60], dv)[0]))
        rec(f"A.range[{name},{t_min:.0f}min]", round(d_cw), "m",
            f"two-body {d_2b:.0f} m ({d_2b - d_cw:+.0f} m)")

# Recontact: a purely radial impulse gives a closed CW ellipse that returns to the
# stage after one period. Find the two-body closest approach near t = T.
tt = np.linspace(0.9 * T, 1.1 * T, 4001)
rel = twobody_rel(list(tt), AX["radial"])
dist = np.linalg.norm(rel, axis=1)
k = int(dist.argmin())
rec("A.radial_recontact_cw", 0.0, "m", "CW: x,y return to 0 at t = T for a radial impulse")
rec("A.radial_min_range_2body", round(float(dist[k]), 1), "m",
    f"two-body minimum near one period, at t = {tt[k] / 60:.2f} min")
rec("A.radial_max_along_excursion", round(4 * V_SEP / n), "m", "CW: |y|max = 4 dv/n at half period")
rec("A.radial_max_radial_excursion", round(V_SEP / n), "m", "CW: |x|max = dv/n")
# Second-order energy change for the radial case: da = a * dv^2/v^2  (vis-viva)
da_rad = a * (V_SEP / v) ** 2
rec("A.radial_da_second_order", round(da_rad, 2), "m", "vis-viva: da/a = (dv/v)^2 for a radial dv")
rec("A.radial_drift_per_orbit_est", round(3 * math.pi * da_rad, 1), "m",
    "along-track drift per orbit 3 pi da")
# Along-track drift per orbit and period change
drift = abs(cw_pos(T, AX["along"])[1])
rec("A.along_drift_per_orbit", round(drift / 1e3, 2), "km", "6 pi dv / n")
d2b = abs(twobody_rel([T], AX["along"])[0][1])
rec("A.along_drift_per_orbit_2body", round(d2b / 1e3, 2), "km", "two-body after one CW period")
rec("A.dT_per_m_s", round(3 * T / v, 2), "s per m/s", "dT = 3 T dv / v")
# 2.4 m/s along-track (problem 5, top of the EXOpod band)
rec("P5.drift_2p4", round(abs(cw_pos(T, (0, 2.4, 0))[1]) / 1e3, 2), "km", "6 pi dv/n, 2.4 m/s")
rec("P5.dT_2p4", round(3 * T / v * 2.4, 2), "s", "3 T dv / v")
rec("P5.range45_2p4", round(float(np.linalg.norm(cw_pos(2700, (0, 2.4, 0))))), "m", "CW range at 45 min")
rec("P5.range30_1p2", round(float(np.linalg.norm(cw_pos(1800, (0, 1.2, 0))))), "m", "CW range at 30 min, 1.2 m/s")
# 0.5 m/s radial (problem 1)
rec("P1.radial0p5_max_along", round(4 * 0.5 / n), "m", "4 dv/n")
rel05 = twobody_rel(list(tt), (0.5, 0, 0))
rec("P1.radial0p5_min_range_2body", round(float(np.linalg.norm(rel05, axis=1).min()), 2), "m",
    "two-body minimum near one period")

# ------------------------------------------------------------------ B error growth


def along_err(dv, t):
    """Secular along-track position error |y| ~ 3 dv t for an unmodelled along-track dv."""
    return abs(cw_pos(t, (0, dv, 0))[1])


for t_h in (2.0, 6.0, 12.0, 24.0):
    e = along_err(V_SEP, t_h * 3600)
    rec(f"B.along_err[1.5m/s,{t_h:.0f}h]", round(e / 1e3, 1), "km",
        f"AOS time error {e / v:.1f} s (|y|/v)")
for t_h in (24.0,):
    e = along_err(0.2, t_h * 3600)
    rec("P2.along_err[0.2m/s,24h]", round(e / 1e3, 1), "km", f"time error {e / v:.2f} s")
    rec("P2.along_err_secular_only", round(3 * 0.2 * t_h * 3600 / 1e3, 1), "km", "3 dv t")

for t_h in (2.0, 6.0, 24.0):
    e = along_err(V_SEP, t_h * 3600)
    for rho in (1000e3, 2000e3):
        rec(f"B.point_err[{t_h:.0f}h,{rho / 1e3:.0f}km]", round(math.degrees(math.atan(e / rho)), 2), "deg",
            "angle subtended by the along-track error at the given slant range")
lam = C / (ttc["dl_freq_mhz"] * 1e6)
hpbw = {}
for st in gsp["ground_stations"]:
    if st["name"] in ("Iqaluit", "Troll"):
        bw = math.degrees(70 * lam / st["antenna_diameter_m"]) if False else 70 * lam / st["antenna_diameter_m"]
        hpbw[st["name"]] = bw
        rec(f"B.hpbw[{st['name']}]", round(bw, 2), "deg",
            f"70 lambda/D, D = {st['antenna_diameter_m']} m, lambda = {lam * 100:.2f} cm")

# ------------------------------------------------------------------ C passes
sat = Satrec.twoline2rv(orbit["tle_line1"], orbit["tle_line2"])
T0 = datetime.fromisoformat(orbit["t0_epoch"].replace("Z", "+00:00"))


def gmst(jd_ut1):
    t = (jd_ut1 - 2451545.0) / 36525.0
    g = (67310.54841 + (876600 * 3600 + 8640184.812866) * t + 0.093104 * t * t
         - 6.2e-6 * t ** 3) % 86400
    return math.radians(g / 240.0)


def station_ecef(lat, lon, h):
    la, lo = math.radians(lat), math.radians(lon)
    e2 = F_WGS * (2 - F_WGS)
    N = RE_EQ / math.sqrt(1 - e2 * math.sin(la) ** 2)
    return np.array([(N + h) * math.cos(la) * math.cos(lo), (N + h) * math.cos(la) * math.sin(lo),
                     (N * (1 - e2) + h) * math.sin(la)]), la, lo


STATIONS = {}
for s in orbit["ground_stations"]:
    p, la, lo = station_ecef(s["lat_deg"], s["lon_deg"], s["alt_km"] * 1e3)
    up = np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
    STATIONS[s["name"]] = (p, up, s["min_elevation_deg"])

STEP = 10.0
HORIZON_H = 36.0
N_STEP = int(HORIZON_H * 3600 / STEP) + 1
tgrid = np.arange(N_STEP) * STEP
jd0, fr0 = jday(T0.year, T0.month, T0.day, T0.hour, T0.minute, T0.second)
jds = np.full(N_STEP, jd0)
frs = fr0 + tgrid / 86400.0
err, r_teme, v_teme = sat.sgp4_array(jds, frs)
assert not err.any()
r_teme = r_teme * 1e3
EL = {}
for name, (p, up, mask) in STATIONS.items():
    els = np.empty(N_STEP)
    for i in range(N_STEP):
        th = gmst(jds[i] + frs[i])
        c, s_ = math.cos(th), math.sin(th)
        x, y, z = r_teme[i]
        recef = np.array([c * x + s_ * y, -s_ * x + c * y, z])
        d = recef - p
        els[i] = math.degrees(math.asin(d @ up / np.linalg.norm(d)))
    EL[name] = els


def passes(name, t_from=0.0, t_to=HORIZON_H * 3600):
    """List of (aos, los, max_el) in seconds after T0 for one station."""
    p_, up_, mask = STATIONS[name]
    vis = EL[name] >= mask
    out = []
    i = 0
    while i < N_STEP:
        if vis[i]:
            j = i
            while j + 1 < N_STEP and vis[j + 1]:
                j += 1
            if tgrid[j] >= t_from and tgrid[i] <= t_to:
                out.append((float(tgrid[i]), float(tgrid[j]), float(EL[name][i:j + 1].max())))
            i = j + 1
        else:
            i += 1
    return out


T_RX_ON = sim["phases"]["separation_timer_s"] + 30.0     # receiver on (manual 09_leop 3.1 POWER_STABILIZE after timer; X9)
T_RF_NOW = sim["phases"]["separation_timer_s"] + 30 + 60 + 10   # H4b
T_RF_X8 = 2700.0                                          # [EXTENSION X8]
MIN_USE = 240.0   # [ASSUMPTION: a pass is usable for LEOP-001 if >= 4 min remain after TX enable]

rec("C.first_RF_now", round(T_RF_NOW / 60, 2), "min", "H4b")
rec("C.first_RF_X8", round(T_RF_X8 / 60, 2), "min", "X8")

LEOP_ST = ["Iqaluit", "Troll"]
ALL_ST = list(STATIONS)
pass_table = []
for name in ALL_ST:
    for (aos, los, mx) in passes(name, 0, 12 * 3600):
        pass_table.append({"station": name, "aos_min": round(aos / 60, 1), "los_min": round(los / 60, 1),
                           "dur_min": round((los - aos) / 60, 1), "max_el": round(mx, 1)})
pass_table.sort(key=lambda r: r["aos_min"])


def first_usable(t_sep, t_enable, stations):
    """First pass (AOS-relative time after separation) with >= MIN_USE s after enable."""
    best = None
    for name in stations:
        for (aos, los, mx) in passes(name, t_sep, t_sep + 30 * 3600):
            start = max(aos, t_sep + t_enable)
            if los - start >= MIN_USE:
                cand = (start - t_sep, name, aos - t_sep, los - t_sep, mx)
                if best is None or cand[0] < best[0]:
                    best = cand
                break
    return best


for label, st in (("LEOP", LEOP_ST), ("ALL5", ALL_ST)):
    for tag, ten in (("now", T_RF_NOW), ("X8", T_RF_X8)):
        b = first_usable(0.0, ten, st)
        rec(f"C.first_contact[{label},{tag}]", round(b[0] / 60, 1), "min",
            f"{b[1]} pass AOS {b[2] / 60:.1f} min LOS {b[3] / 60:.1f} min, max el {b[4]:.1f} deg")

# Sweep over separation times across one day (every 5 min)
sweep = {}
for label, st in (("LEOP", LEOP_ST), ("ALL5", ALL_ST)):
    d_now, d_x8 = [], []
    for ts in np.arange(0, 86400, 300.0):
        b1 = first_usable(ts, T_RF_NOW, st)
        b2 = first_usable(ts, T_RF_X8, st)
        d_now.append(b1[0])
        d_x8.append(b2[0])
    d_now, d_x8 = np.array(d_now), np.array(d_x8)
    delay = d_x8 - d_now
    lost = delay > 15 * 60       # X8 pushes first contact to a later pass
    sweep[label] = {"now": d_now.tolist(), "x8": d_x8.tolist()}
    rec(f"C.sweep[{label}].median_now", round(float(np.median(d_now)) / 60, 1), "min",
        "first usable contact after separation, 288 separation times over a day")
    rec(f"C.sweep[{label}].p90_now", round(float(np.percentile(d_now, 90)) / 60, 1), "min", "90th percentile")
    rec(f"C.sweep[{label}].max_now", round(float(d_now.max()) / 60, 1), "min", "worst case")
    rec(f"C.sweep[{label}].median_X8", round(float(np.median(d_x8)) / 60, 1), "min", "")
    rec(f"C.sweep[{label}].p90_X8", round(float(np.percentile(d_x8, 90)) / 60, 1), "min", "")
    rec(f"C.sweep[{label}].max_X8", round(float(d_x8.max()) / 60, 1), "min", "")
    rec(f"C.sweep[{label}].mean_delay_X8", round(float(delay.mean()) / 60, 1), "min",
        "mean extra wait for the X8 timer")
    rec(f"C.sweep[{label}].frac_pass_lost_X8", round(100 * float(lost.mean()), 1), "%",
        "share of separation times where X8 moves first contact to a later pass (>15 min later)")
    rec(f"C.sweep[{label}].frac_delayed_X8", round(100 * float((delay > 1).mean()), 1), "%",
        "share of separation times where X8 delays first contact at all")

# Second usable pass after the first one (missed-pass case), per station set
for label, st in (("LEOP", LEOP_ST), ("ALL5", ALL_ST)):
    gaps, firsts = [], []
    for ts in np.arange(0, 86400, 300.0):
        b = first_usable(ts, T_RF_NOW, st)
        firsts.append(b[0])
        t_first_los = b[3]
        nxt = None
        for name in st:
            for (aos, los, mx) in passes(name, ts + t_first_los + 60, ts + 30 * 3600):
                if aos > ts + t_first_los and los - aos >= MIN_USE:
                    c_ = aos - ts
                    nxt = c_ if nxt is None else min(nxt, c_)
                    break
        gaps.append(nxt)
    gaps = np.array(gaps)
    rec(f"C.second_contact[{label}].max", round(float(gaps.max()) / 3600, 2), "h",
        "worst-case time from separation to the SECOND usable pass (first one missed)")
    rec(f"C.second_contact[{label}].p90", round(float(np.percentile(gaps, 90)) / 3600, 2), "h", "90th percentile")
    rec(f"C.first_contact_worst[{label}]", round(float(max(firsts)) / 3600, 2), "h", "worst first usable pass")

# ------------------------------------------------------------------ D energy
sp = eps["solar_panels"]
al = eps["array_losses"]
K = (1361 * eps["cell_efficiency"] * al["inherent_degradation"]
     * (1 + al["temp_coeff_per_c"] * (al["array_temp_sunlit_c"] - al["temp_ref_c"]))
     * 0.97 * al["harness_efficiency"])
A_body = sum(sp[k] for k in ("px_area_m2", "mx_area_m2", "py_area_m2", "my_area_m2", "pz_area_m2", "mz_area_m2"))
A_wing = sp["wing_py_area_m2"] + sp["wing_my_area_m2"]
F_ECL = 0.372   # O1 NUMBER_LOG worst eclipse fraction
P_load = eps["obc_power_w"] + eps["transponder_rx_power_w"] + ttc["beacon"]["dc_power_w"]
P_tumble = K * A_body / 4 * (1 - F_ECL)
rec("D.K", round(K, 1), "W/m^2", "H3a")
rec("D.P_tumble_stowed", round(P_tumble, 2), "W", "H3c")
rec("D.P_load_beacon", round(P_load, 1), "W", "H3d")
rec("D.balance_stowed", round(P_tumble - P_load, 2), "W", "H3e")
# Flat spin with the spin axis toward the Sun: only the face on the axis sees the Sun
for face in ("pz", "mz", "px"):
    A_f = sp[f"{face}_area_m2"]
    P_f = K * A_f * (1 - F_ECL)
    rec(f"D.spin_axis_sun[{face}]", round(P_f, 2), "W", f"orbit average, face {face} toward the Sun")
# Wings deployed, still tumbling: wings are one-sided flat plates, mean projected area A/4
P_tumble_wings = K * (A_body + A_wing) / 4 * (1 - F_ECL)
rec("D.P_tumble_wings", round(P_tumble_wings, 2), "W", "body + wings, uniform tumble")
rec("D.balance_tumble_wings", round(P_tumble_wings - P_load, 2), "W", "beacon-mode load")
# Wing deployment energy: 2 A for 30 s per wing at 28.8 V (eps.yaml wing_deploy_time_s; PLAN Ch 8 P6)
E_deploy = 2 * 2.0 * sp["wing_deploy_time_s"] * eps["battery"]["voltage_nom"] / 3600
rec("D.E_wing_deploy", round(E_deploy, 2), "Wh", "2 wings x 2 A x 30 s x 28.8 V")
# S-band contact: TX 5 W (eps.yaml transponder_power_w) for the 300 s hold per TC
E_tx = eps.get("transponder_power_w", 5.0) * sim["ttc"]["auto_tx_hold_s"] / 3600
rec("D.wing_payback_min", round(E_deploy / (P_tumble_wings - P_load) * 60, 1), "min",
    "deployment energy / balance gain with wings out (tumbling)")
rec("P6.wing_first_gain_detumble", round((P_tumble_wings - P_tumble) * 4322 / 3600, 1), "Wh",
    "(balance with wings - balance stowed) x 4322 s detumble (aocs.yaml sweep)")
rec("A.half_period", round(T / 120, 1), "min", "cross-track range returns to zero at T/2")
rec("D.E_tx_hold", round(E_tx, 3), "Wh", "one 300 s TX hold at 5 W")
# SoC at the first LEOP contact (t0 separation, configured timer), battery-only bound and neutral case
cap = eps["battery"]["capacity_wh"]
soc0 = sim["eps"]["initial"]["soc_pct"]
t_fc = R["C.first_contact[LEOP,now]"]["value"] * 60
soc_batt_only = soc0 - P_load * (t_fc - T_RX_ON + 0) / 3600 / cap * 100 - eps["obc_power_w"] * 0
# During the timer everything is off (X9): load starts at T_RX_ON
rec("D.SoC_first_contact_batt_only", round(soc0 - P_load * max(t_fc - T_RX_ON, 0) / 3600 / cap * 100, 1), "%",
    "no Sun at all from separation to the first LEOP pass")
rec("D.SoC_first_contact_neutral", round(soc0 + (P_tumble - P_load) * max(t_fc - T_RX_ON, 0) / 3600 / cap * 100, 1),
    "%", "orbit-average balance H3e")
uv_soc = (sim["eps"]["bus_protection"]["uv_v"] - eps["battery"]["soc_0_v"]) / \
         (eps["battery"]["soc_100_v"] - eps["battery"]["soc_0_v"]) * 100
rec("D.SoC_UV", round(uv_soc, 1), "%", "H3f basis")
rec("D.endurance_batt_only", round(cap * (soc0 - uv_soc) / 100 / P_load, 2), "h", "H3f")

# ------------------------------------------------------------------ F required separation SoC
def soc_needed(t_contact_s):
    t_on = max(t_contact_s - T_RX_ON, 0.0)
    return uv_soc + P_load * t_on / 3600 / cap * 100, t_on


for label in ("LEOP", "ALL5"):
    s1, t1 = soc_needed(R[f"C.first_contact_worst[{label}]"]["value"] * 3600)
    s2, t2 = soc_needed(R[f"C.second_contact[{label}].max"]["value"] * 3600)
    rec(f"F.SoC_req_first[{label}]", round(s1, 1), "%",
        f"battery-only (no Sun) to the worst-case FIRST usable pass, {t1 / 3600:.2f} h of load")
    rec(f"F.SoC_req_second[{label}]", round(s2, 1), "%",
        f"battery-only (no Sun) to the worst-case SECOND usable pass, {t2 / 3600:.2f} h of load")
# Endurance at 90 % covers how many hours of load after receiver-on
rec("F.cover_h_at_90", round(cap * (soc0 - uv_soc) / 100 / P_load, 2), "h", "same as H3f")

# ------------------------------------------------------------------ E Doppler identification
f_dl = ttc["dl_freq_mhz"] * 1e6
# Two objects 1.5 m/s apart along-track; time offset of TCA after 6 h
dt_tca = along_err(V_SEP, 6 * 3600) / v
# Doppler slope at TCA for a pass with minimum range rho_min: df/dt = f v_rel^2 / (c rho_min)
v_rel = v - OMEGA_E * RE_EQ * math.cos(math.radians(63.7))  # rough ground-relative speed at Iqaluit latitude
for rho_min in (600e3, 1500e3):
    slope = f_dl * v ** 2 / (C * rho_min)
    rec(f"E.doppler_slope[{rho_min / 1e3:.0f}km]", round(slope), "Hz/s", "f v^2 /(c rho_min), overhead-ish pass")
    rec(f"E.df_at_TCA[{rho_min / 1e3:.0f}km]", round(slope * dt_tca / 1e3, 1), "kHz",
        f"two objects with TCA {dt_tca:.1f} s apart")
rec("E.dt_TCA_6h", round(dt_tca, 1), "s", "1.5 m/s along-track, 6 h after separation")
rec("E.doppler_max", round(f_dl * v / C / 1e3, 1), "kHz", "upper bound f v / c")

# ------------------------------------------------------------------ cross-check with the simulator propagator
xcheck = None
code = r'''
import sys, json, yaml
from datetime import datetime, timedelta
sys.path.insert(0, sys.argv[1])
from smo_common.orbit.propagator import OrbitPropagator, GroundStation
o = yaml.safe_load(open(sys.argv[2]))
gs = [GroundStation(name=s["name"], lat_deg=s["lat_deg"], lon_deg=s["lon_deg"], alt_km=s["alt_km"],
                    min_elevation_deg=s["min_elevation_deg"]) for s in o["ground_stations"]]
p = OrbitPropagator(o["tle_line1"], o["tle_line2"], ground_stations=gs)
t0 = datetime.fromisoformat(o["t0_epoch"].replace("Z", "+00:00"))
p.reset(t0)
w = p.contact_windows(duration_s=12*3600, step_s=10.0)
def tm(v):
    v = datetime.fromisoformat(str(v).replace("Z", "+00:00")) if not isinstance(v, datetime) else v
    if v.tzinfo is None:
        from datetime import timezone
        v = v.replace(tzinfo=timezone.utc)
    return (v - t0).total_seconds() / 60
print(json.dumps([[x["gs_name"], tm(x["aos"]), tm(x["los"])] for x in w]))
'''
try:
    out = subprocess.run([sys.executable, "-c", code, str(REPO / "sim/packages/smo-common/src"),
                          str(CFG / "orbit.yaml")], capture_output=True, text=True, timeout=300)
    if out.returncode == 0:
        sim_w = json.loads(out.stdout.strip().splitlines()[-1])
        diffs = []
        for row in pass_table:
            cands = [s for s in sim_w if s[0] == row["station"]]
            if cands:
                best = min(cands, key=lambda s: abs(s[1] - row["aos_min"]))
                diffs.append(abs(best[1] - row["aos_min"]) * 60)
        xcheck = {"n_sim": len(sim_w), "n_here": len(pass_table), "max_aos_diff_s": max(diffs)}
        rec("C.check.sim_propagator", round(xcheck["max_aos_diff_s"]), "s",
            f"max AOS difference vs smo_common contact_windows ({xcheck['n_sim']} vs "
            f"{xcheck['n_here']} passes in 12 h)")
    else:
        rec("C.check.sim_propagator", None, "s", "smo_common not runnable: " + out.stderr[-200:])
except Exception as exc:  # pragma: no cover
    rec("C.check.sim_propagator", None, "s", f"not run: {exc}")

# ------------------------------------------------------------------ outputs
R["_pass_table_12h"] = pass_table
R["_sweep"] = sweep


def main():
    for k, val in R.items():
        if k.startswith("_"):
            continue
        print(f"{k:<45} {val['value']!s:>12} {val['unit']:<10} {val['note']}")
    print("\nPasses in the first 12 h after separation at", orbit["t0_epoch"])
    for r_ in pass_table:
        print(f"  {r_['station']:<10} AOS {r_['aos_min']:7.1f} LOS {r_['los_min']:7.1f}"
              f" dur {r_['dur_min']:5.1f} max el {r_['max_el']:5.1f}")
    (HERE / "ch13_results.json").write_text(json.dumps(R, indent=1))


if __name__ == "__main__":
    main()
