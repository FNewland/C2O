#!/usr/bin/env python3
"""D3_calc.py — derived numbers for Book 2 Chapters 7-11 (agent D3).

Every value printed here is computed from the EOSAT-1 simulator configuration
(sim/configs/eosat1/*) with the repository's own SGP4 propagator and shadow
model (smo_common.orbit), so the book agrees with what the simulator flies.

Run from the repository root:

    PYTHONPATH=sim/packages/smo-common/src python3 \
        books/O1-spacecraft-mission-operations/scripts/D3_calc.py

The orbit-average power figures quoted in Chapter 8 are NOT recomputed here
(they need the full EPS/TCS models); they come from the simulator's own
closure tool, run unmodified:

    cd sim && PYTHONPATH=packages/smo-common/src:packages/smo-simulator/src \
        python3 tools/power_budget.py --profile all --report md

Output of that run (28 Nov 2026) is recorded in review/D3.md.
"""
from __future__ import annotations

import math
import statistics
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]          # repo root (c2o/)
CFG = ROOT / "sim" / "configs" / "eosat1"

from smo_common.orbit.propagator import OrbitPropagator, GroundStation  # noqa: E402


def load(rel: str) -> dict:
    return yaml.safe_load((CFG / rel).read_text(encoding="utf-8"))


orbit = load("orbit.yaml")
ttc = load("subsystems/ttc.yaml")
planner = load("planning/planner.yaml")
payload = load("subsystems/payload.yaml")
prop = load("subsystems/prop.yaml")
eps = load("subsystems/eps.yaml")
pus = load("mcs/pus_services.yaml")
acts = {a["name"]: a for a in load("planning/activity_types.yaml")["activity_types"]}

T0 = datetime.fromisoformat(orbit["t0_epoch"].replace("Z", "+00:00"))
HOURS = 48.0
STEP = 10.0

# ---------------------------------------------------------------- orbit
n_rev_day = float(orbit["tle_line2"][52:63])
period_min = 1440.0 / n_rev_day
mu = 398600.4418
a_km = (mu * (period_min * 60.0 / (2 * math.pi)) ** 2) ** (1 / 3)
v_kms = math.sqrt(mu / a_km)


def stations(mask_override: float | None = None):
    out = []
    for g in orbit["ground_stations"]:
        out.append(GroundStation(
            name=g["name"], lat_deg=g["lat_deg"], lon_deg=g["lon_deg"],
            alt_km=g["alt_km"],
            min_elevation_deg=mask_override if mask_override is not None
            else g["min_elevation_deg"]))
    return out


def windows(mask: float | None):
    p = OrbitPropagator(orbit["tle_line1"], orbit["tle_line2"],
                        ground_stations=stations(mask),
                        earth_radius_km=orbit["earth_radius_km"])
    p.reset(T0)
    return p, p.contact_windows(duration_s=HOURS * 3600.0, step_s=STEP)


prop5, w5 = windows(None)          # 5 deg canonical masks
_, w10 = windows(10.0)             # HIGH-tier elevation gate

days = HOURS / 24.0
per_station = {}
for w in w5:
    per_station.setdefault(w["gs_name"], []).append(w)
per_station10 = {}
for w in w10:
    per_station10.setdefault(w["gs_name"], []).append(w)

# merged contact time (union of all stations) and gaps
iv = sorted((datetime.fromisoformat(w["aos"]), datetime.fromisoformat(w["los"])) for w in w5)
merged = []
for s, e in iv:
    if merged and s <= merged[-1][1]:
        merged[-1][1] = max(merged[-1][1], e)
    else:
        merged.append([s, e])
union_s = sum((e - s).total_seconds() for s, e in merged)
gaps_min = [(b[0] - a[1]).total_seconds() / 60 for a, b in zip(merged, merged[1:])]

durs = [w["duration_s"] for w in w5]
durs10 = [w["duration_s"] for w in w10]

# ---------------------------------------------------------------- eclipse (epoch day)
ecl = []
inside = False
t = T0
start = None
while (t - T0).total_seconds() < 24 * 3600:
    u = prop5._umbra_at(t)
    if u and not inside:
        inside, start = True, t
    elif inside and not u:
        inside = False
        ecl.append((t - start).total_seconds())
    t += timedelta(seconds=10)
ecl_mean_min = statistics.mean(ecl) / 60
ecl_frac = ecl_mean_min / period_min

# ---------------------------------------------------------------- data
tiers = {t_["name"]: t_ for t_ in ttc["tm_rate_tiers"]}
low_bps = tiers["LOW"]["bps"]
high_bps = tiers["HIGH"]["bps"]
safe_bps = tiers["SAFE"]["bps"]
overhead = planner["budget"]["protocol_overhead"]
img_mb = payload["image_size_mb"]             # MiB in the planner arithmetic
img_bits = img_mb * 1048576 * 8
dump_s_per_image = img_bits / (high_bps * (1 - overhead))
mean_pass_s = statistics.mean(durs)
mean_pass10_s = statistics.mean(durs10)
low_mb_per_pass = low_bps * (1 - overhead) * mean_pass_s / 8 / 1048576
high_mb_per_pass10 = high_bps * (1 - overhead) * mean_pass10_s / 8 / 1048576
images_per_pass10 = high_mb_per_pass10 / img_mb
uplink_bps = ttc["tc_uplink_rate_bps"]
dump_dwell = acts["data_dump"]["timing"]["dump_dwell_s"]
dump_mb = high_bps * (1 - overhead) * dump_dwell / 8 / 1048576

# ---------------------------------------------------------------- energy per activity (planner booking)
batt_wh = eps["battery"]["capacity_wh"]
act_wh = {k: v["power_w"] * v["duration_s"] / 3600 for k, v in acts.items()}

# ---------------------------------------------------------------- propulsion
g0 = 9.80665
m_dry = prop["sc_dry_mass_kg"]
m_p = prop["propellant_mass_kg"]
lnr = math.log((m_dry + m_p) / m_dry)
dv_bol = prop["isp_bol_s"] * g0 * lnr
dv_eol = prop["isp_eol_s"] * g0 * lnr
dv_mean = 0.5 * (prop["isp_bol_s"] + prop["isp_eol_s"]) * g0 * lnr
# semi-major-axis change per 1 m/s tangential (Gauss, circular): da = 2 a dv / v
da_per_mps = 2 * a_km * (1.0 / 1000.0) / v_kms
# burn time for 1 m/s at BOL thrust
burn_s_1mps = (m_dry + m_p) * 1.0 / prop["thrust_bol_n"]

# ---------------------------------------------------------------- report
P = print
P(f"Epoch {T0.isoformat()}  span {HOURS:.0f} h  step {STEP:.0f} s")
P(f"Mean motion {n_rev_day} rev/day -> period {period_min:.2f} min, a = {a_km:.1f} km, v = {v_kms:.3f} km/s")
P(f"Passes (5 deg masks): {len(w5)} in {HOURS:.0f} h = {len(w5)/days:.1f}/day")
for name, ws in sorted(per_station.items()):
    d = [w["duration_s"] for w in ws]
    e = [w["max_elevation_deg"] for w in ws]
    n10 = len(per_station10.get(name, []))
    P(f"  {name:10s} {len(ws):3d} passes ({len(ws)/days:4.1f}/day)  mean {statistics.mean(d)/60:4.1f} min"
      f"  max {max(d)/60:4.1f} min  median max-el {statistics.median(e):5.1f} deg  passes reaching 10 deg: {n10}")
P(f"Mean pass (all stations) {mean_pass_s:.0f} s = {mean_pass_s/60:.1f} min; longest {max(durs)/60:.1f} min")
P(f"Mean time above 10 deg per pass that reaches it: {mean_pass10_s:.0f} s ({len(w10)} such passes in {HOURS:.0f} h)")
P(f"Merged contact: {union_s/3600/days:.2f} h/day = {100*union_s/(HOURS*3600):.1f} % of time; "
  f"gaps n={len(gaps_min)} median {statistics.median(gaps_min):.1f} min max {max(gaps_min):.1f} min")
P(f"Eclipse on epoch day: {len(ecl)} eclipses, mean {ecl_mean_min:.1f} min, fraction {ecl_frac:.3f}")
P("")
P(f"TM ladder: SAFE {safe_bps} / LOW {low_bps} / HIGH {high_bps} bps; TC uplink {uplink_bps} bps; overhead {overhead}")
P(f"One {img_mb} MiB image at HIGH: {dump_s_per_image:.1f} s")
P(f"data_dump dwell {dump_dwell} s moves {dump_mb:.2f} MiB")
P(f"LOW tier, mean pass: {low_mb_per_pass:.2f} MiB usable")
P(f"HIGH tier, mean >=10 deg arc: {high_mb_per_pass10:.2f} MiB = {images_per_pass10:.2f} images")
P(f"Payload mass memory {payload['total_storage_mb']} MB = {payload['total_storage_mb']/img_mb:.0f} images")
P("")
P(f"Battery {batt_wh} Wh; planner SoC floor {planner['budget']['min_soc_percent']} %, initial {planner['budget']['initial_soc_percent']} %")
for k, v in act_wh.items():
    a = acts[k]
    P(f"  {k:24s} {a['duration_s']:5d} s  {a['power_w']:4} W  {v:6.2f} Wh  ({100*v/batt_wh:4.1f} % of battery)  proc {a.get('procedure_ref')}")
P("")
P(f"S11 capacity {pus['services']['s11']['max_commands'] if 'services' in pus else 'see file'}")
P("")
P(f"Propulsion: dry {m_dry} kg, propellant {m_p} kg, Isp {prop['isp_bol_s']}/{prop['isp_eol_s']} s")
P(f"  dV BOL Isp {dv_bol:.1f} m/s, EOL Isp {dv_eol:.1f} m/s, mean Isp {dv_mean:.1f} m/s")
P(f"  da per 1 m/s tangential: {da_per_mps:.2f} km; burn time for 1 m/s at {prop['thrust_bol_n']} N: {burn_s_1mps:.0f} s")

# period change and along-track timing shift after 24 h for +1 m/s prograde
dP_per_orbit = 1.5 * da_per_mps / a_km * period_min * 60
shift_24h = dP_per_orbit * n_rev_day
P(f"  +1 m/s prograde: period +{dP_per_orbit:.2f} s per orbit; arrival {shift_24h:.1f} s LATER after 24 h")
P(f"  0.05 m/s CAM burn time at {prop['thrust_bol_n']} N: {(m_dry+m_p)*0.05/prop['thrust_bol_n']:.1f} s")

# ---------------------------------------------------------------- CAM sizing (linearised along-track drift)
# A small tangential dv changes the period; after time t the along-track
# displacement grows as |ds| ~ 3 * dv * t (Clohessy-Wiltshire secular term).
for orbits in (1, 2, 3):
    t_lead = orbits * period_min * 60
    dv_500 = 500.0 / (3 * t_lead)
    P(f"CAM: 500 m along-track at {orbits} orbit(s) lead ({t_lead/3600:.2f} h) needs {1000*dv_500:.1f} mm/s; "
      f"0.05 m/s gives {3*0.05*t_lead/1000:.2f} km")

# ---------------------------------------------------------------- HK store coverage (S15 store 1, circular)
hk = load("telemetry/hk_structures.yaml")["structures"]
stores = {s_["id"]: s_ for s_ in pus["services"]["s15"]["stores"]}
cap = stores[1]["capacity_packets"]
all_rate = sum(1.0 / s_["interval_s"] for s_ in hk)
boot_sids = {1, 11}                     # simulation.yaml default_enabled_sids
boot_rate = sum(1.0 / s_["interval_s"] for s_ in hk if s_["sid"] in boot_sids)
P("")
P(f"S15 stores: " + "; ".join(f"{v['id']} {v['name']} {v['capacity_packets']} pkts"
                              f"{' circular' if v.get('circular') else ''}" for v in stores.values()))
P(f"HK store {cap} packets: all {len(hk)} HK reports enabled -> {all_rate:.2f} pkt/s -> "
  f"{cap/all_rate/3600:.2f} h = {cap/all_rate/60/period_min:.1f} orbits of history")
P(f"  boot set (SIDs 1, 11) -> {boot_rate:.2f} pkt/s -> {cap/boot_rate/3600:.2f} h")

# ---------------------------------------------------------------- Doppler and range over the highest pass
c_kms = 299792.458
f_dl = ttc["dl_freq_mhz"] * 1e6
f_ul = ttc["ul_freq_mhz"] * 1e6
best = max(w5, key=lambda w: w["max_elevation_deg"])
aos = datetime.fromisoformat(best["aos"])
los = datetime.fromisoformat(best["los"])
rr_max = 0.0
rng_min, rng_max = 1e9, 0.0
t = aos
prev = None
while t <= los:
    g = prop5.station_geometry_at(t, best["gs_name"])
    if g:
        rng_min = min(rng_min, g["range_km"])
        rng_max = max(rng_max, g["range_km"])
        if prev is not None:
            rr_max = max(rr_max, abs(g["range_km"] - prev) / 1.0)
        prev = g["range_km"]
    t += timedelta(seconds=1)
P("")
P(f"Highest pass in window: {best['gs_name']} max el {best['max_elevation_deg']} deg, {best['duration_s']/60:.1f} min")
P(f"  slant range {rng_min:.0f}-{rng_max:.0f} km; one-way light time {1000*rng_min/c_kms:.2f}-{1000*rng_max/c_kms:.2f} ms")
P(f"  max |range rate| {rr_max:.2f} km/s -> downlink Doppler +/-{rr_max/c_kms*f_dl/1e3:.0f} kHz at {f_dl/1e6:.0f} MHz, "
  f"uplink +/-{rr_max/c_kms*f_ul/1e3:.0f} kHz at {f_ul/1e6:.0f} MHz")
