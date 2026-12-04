#!/usr/bin/env python3
"""P2 Chapter 10 -- GNSS radio-occultation counts for EOSAT-1 (WE10.1).

EOSAT-1 is propagated with SGP4 from the canonical TLE in orbit.yaml (the same
model and elements as smo_common.orbit.propagator). The GPS constellation is a
nominal 31-satellite, six-plane, 55-degree Keplerian constellation
[ASSUMPTION]. An occultation event is a crossing of the straight-line tangent
height through 0 km (spherical Earth, 6371 km as in orbit.yaml). Setting events
seen within +-45 deg azimuth of the anti-velocity direction are counted for an
aft-looking antenna; rising events within +-45 deg of the velocity direction
for a fore-looking one.

Independent check: analytic count. A distant source at angle beta from the
orbit plane is occulted twice per orbit if |beta| < rho, where sin(rho) =
R_E/(R_E+h); the setting azimuth satisfies sin(az) = sin(beta)/sin(rho). For an
isotropic sky the fraction of sources with |beta| < rho is sin(rho), and with
|az| <= 45 deg it is sin(rho) sin(45 deg).

Run: python3 analysis/ch10_occultation_count.py -> stdout + ch10_occultation_count.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml
from sgp4.api import Satrec, jday

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
RE = float(orbit["earth_radius_km"])
H_KM = float(orbit["altitude_km"])
N_REV = float(orbit["tle_line2"][52:63])
MU = 398600.4418

sat = Satrec.twoline2rv(orbit["tle_line1"], orbit["tle_line2"])
jd0, fr0 = jday(2026, 8, 20, 12, 0, 0.0)   # t0_epoch = TLE epoch
DT = 5.0
T_END = 86400.0
t = np.arange(0.0, T_END + DT, DT)
jd = np.full_like(t, jd0)
fr = fr0 + t / 86400.0
err, r_l, v_l = sat.sgp4_array(jd, fr)
assert not err.any()

# ---------------------------------------------------------------- GPS constellation [ASSUMPTION]
A_GPS = 26559.7
INC = math.radians(55.0)
per_plane = [6, 5, 5, 5, 5, 5]
n_gps = sum(per_plane)
w_gps = math.sqrt(MU / A_GPS ** 3)
gps = []
for p, n in enumerate(per_plane):
    raan = math.radians(60.0 * p)
    for k in range(n):
        u0 = 2 * math.pi * k / n + math.radians(15.0 * p)
        gps.append((raan, u0))

def gps_pos(raan, u0, tt):
    u = u0 + w_gps * tt
    x_orb = A_GPS * np.cos(u); y_orb = A_GPS * np.sin(u)
    cO, sO, ci, si = math.cos(raan), math.sin(raan), math.cos(INC), math.sin(INC)
    x = cO * x_orb - sO * ci * y_orb
    y = sO * x_orb + cO * ci * y_orb
    z = si * y_orb
    return np.stack([x, y, z], axis=1)

def gmst_rad(jd_full):
    d = jd_full - 2451545.0
    return np.radians((280.46061837 + 360.98564736629 * d) % 360.0)

zhat = r_l / np.linalg.norm(r_l, axis=1)[:, None]
vh = v_l - (np.sum(v_l * zhat, axis=1))[:, None] * zhat
vhat = vh / np.linalg.norm(vh, axis=1)[:, None]

def find_events(wscale=1.0, a_scale=1.0):
  events = []
  for gi, (raan, u0) in enumerate(gps):
    rg = gps_pos(raan, u0, t * wscale) * a_scale
    d = rg - r_l
    dd = np.sum(d * d, axis=1)
    ts = np.clip(-np.sum(r_l * d, axis=1) / dd, 0.0, 1.0)
    ptan = r_l + ts[:, None] * d
    ht = np.linalg.norm(ptan, axis=1) - RE
    s = np.sign(ht)
    idx = np.where(s[:-1] != s[1:])[0]
    for i in idx:
        f = ht[i] / (ht[i] - ht[i + 1])
        kind = "set" if ht[i] > 0 else "rise"
        u = d[i] / math.sqrt(dd[i])
        uh = u - np.dot(u, zhat[i]) * zhat[i]
        uh /= np.linalg.norm(uh)
        az_vel = math.degrees(math.acos(np.clip(np.dot(uh, vhat[i]), -1, 1)))   # 0 = ahead
        p = ptan[i] + f * (ptan[i + 1] - ptan[i])
        th = gmst_rad(jd0 + fr0 + (t[i] + f * DT) / 86400.0)
        xe = math.cos(th) * p[0] + math.sin(th) * p[1]
        ye = -math.sin(th) * p[0] + math.cos(th) * p[1]
        lat = math.degrees(math.asin(p[2] / np.linalg.norm(p)))
        lon = math.degrees(math.atan2(ye, xe))
        events.append(dict(gps=gi, t=float(t[i] + f * DT), kind=kind, az_from_velocity=az_vel,
                           lat=lat, lon=lon))
  return events


events = find_events()
# check runs: GPS frozen in inertial space; and frozen + pushed to 100x distance (source at infinity)
ev_frozen = find_events(0.0)
ev_inf = find_events(0.0, 100.0)
sets = [e for e in events if e["kind"] == "set"]
rises = [e for e in events if e["kind"] == "rise"]
aft = [e for e in sets if e["az_from_velocity"] >= 135.0]
fore = [e for e in rises if e["az_from_velocity"] <= 45.0]

rho = math.asin(RE / (RE + H_KM))
orbits_day = N_REV
an_sets = n_gps * orbits_day * math.sin(rho)
an_aft = n_gps * orbits_day * math.sin(rho) * math.sin(math.radians(45.0))
# discrete analytic: actual GPS directions at t0 against the EOSAT-1 orbit normal at t0
h_vec = np.cross(r_l[0], v_l[0]); h_vec /= np.linalg.norm(h_vec)
betas = []
for raan, u0 in gps:
    g = gps_pos(raan, u0, np.array([0.0]))[0]
    betas.append(math.asin(np.dot(g / np.linalg.norm(g), h_vec)))
betas = np.array(betas)
an_disc_sets = orbits_day * np.sum(np.abs(betas) < rho)
an_disc_aft = orbits_day * np.sum(np.abs(np.sin(betas)) <= math.sin(rho) * math.sin(math.radians(45)))
lat_abs = np.array([abs(e["lat"]) for e in aft])

R = dict(n_gps=n_gps, step_s=DT, duration_h=T_END / 3600,
         events_total=len(events), sets_total=len(sets), rises_total=len(rises),
         aft_sets_45=len(aft), fore_rises_45=len(fore),
         rho_deg=math.degrees(rho), horizon_dip_deg=90 - math.degrees(rho),
         analytic_sets=an_sets, analytic_aft_45=an_aft,
         ratio_sim_analytic_sets=len(sets) / an_sets, ratio_sim_analytic_aft=len(aft) / an_aft,
         aft_frac_poleward_60=float(np.mean(lat_abs >= 60.0)),
         aft_frac_equatorward_30=float(np.mean(lat_abs < 30.0)),
         aft_plus_fore=len(aft) + len(fore),
         analytic_discrete_sets=float(an_disc_sets), analytic_discrete_aft=float(an_disc_aft),
         check_frozen_sets=sum(e["kind"] == "set" for e in ev_frozen),
         check_frozen_inf_sets=sum(e["kind"] == "set" for e in ev_inf),
         check_frozen_inf_aft=sum(e["kind"] == "set" and e["az_from_velocity"] >= 135 for e in ev_inf))
# P2: analytic scaling with altitude (sets per day, aft 45)
for hh in (400.0, 800.0):
    a = RE + hh
    n_day = 86400.0 / (2 * math.pi * math.sqrt(a ** 3 / MU))
    R[f"P2_analytic_aft_{int(hh)}km"] = n_gps * n_day * (RE / a) * math.sin(math.radians(45))
# P4: satellites for 10 000 profiles/day with fore+aft (use simulated per-satellite yield)
R["P4_sats_for_10000"] = math.ceil(10000 / (len(aft) + len(fore)))

out = dict(results=R, aft_events=aft, fore_events=fore)
(HERE / "ch10_occultation_count.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for k, v in R.items():
    print(f"{k:32s} {v:.6g}" if isinstance(v, float) else f"{k:32s} {v}")
