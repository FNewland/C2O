#!/usr/bin/env python3
"""Book 2 number log: the EOSAT-1 numbers the chapters use, read from the frozen
simulator configuration and, where a number is derived, computed here so that
it can be reproduced.

    python3 scripts/number_log.py              # writes ../NUMBER_LOG.md and ../numbers.json
    python3 scripts/number_log.py --no-power   # skip the 20 s power-budget run

Every row carries the config file and key path it came from (paths relative to
sim/configs/eosat1/). Derived rows name their inputs and the formula. Nothing
here edits sim/: the script only reads it, and runs two of the simulator's own
analysis tools read-only (its orbit propagator and tools/power_budget.py).
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import statistics
import subprocess
import sys
from datetime import datetime, timedelta, timezone

import yaml

OPS = pathlib.Path(__file__).resolve().parents[1]          # design/docs/ops_book
REPO = OPS.parents[1]                                      # c2o
SIM = REPO / "sim"
CFG = SIM / "configs" / "eosat1"

MU = 398600.4418          # km^3/s^2 (WGS-84)
RE = 6378.137             # km, equatorial
G0 = 9.80665              # m/s^2


def y(rel: str):
    return yaml.safe_load((CFG / rel).read_text(encoding="utf-8"))


def git(*args) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True).stdout.strip()


ROWS: list[dict] = []


def row(group, name, value, unit, src, key, note=""):
    ROWS.append(dict(group=group, name=name, value=value, unit=unit, source=src, key=key, note=note))
    return value


def fmt(v):
    if isinstance(v, float):
        return "%.6g" % v
    return str(v)


# --------------------------------------------------------------------------- sun / LTAN
def sun_ra_deg(t: datetime) -> float:
    """Low-precision solar right ascension (Astronomical Almanac, ~0.01 deg)."""
    jd = t.timestamp() / 86400.0 + 2440587.5
    n = jd - 2451545.0
    L = (280.460 + 0.9856474 * n) % 360
    g = math.radians((357.528 + 0.9856003 * n) % 360)
    lam = math.radians(L + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g))
    eps = math.radians(23.439 - 0.0000004 * n)
    return math.degrees(math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam))) % 360


# --------------------------------------------------------------------------- sections
def orbit():
    o = y("orbit.yaml")
    m = y("mission.yaml")
    l2 = o["tle_line2"]
    n_rev_day = float(l2[52:63])
    inc = float(l2[8:16]); raan = float(l2[17:25]); ecc = float("0." + l2[26:33].strip())
    row("Orbit", "TLE mean motion", n_rev_day, "rev/day", "orbit.yaml", "tle_line2[52:63]")
    row("Orbit", "Inclination (TLE)", inc, "deg", "orbit.yaml", "tle_line2[8:16]")
    row("Orbit", "Inclination (declared)", o["inclination_deg"], "deg", "orbit.yaml", "inclination_deg",
        "also mission.yaml orbit.inclination_deg = %s" % m["orbit"]["inclination_deg"])
    row("Orbit", "Eccentricity (TLE)", ecc, "", "orbit.yaml", "tle_line2[26:33]")
    row("Orbit", "RAAN at epoch", raan, "deg", "orbit.yaml", "tle_line2[17:25]")
    row("Orbit", "Mean geodetic altitude", o["altitude_km"], "km", "orbit.yaml", "altitude_km",
        "propagated from the TLE, range 503-530 km (config comment); mission.yaml orbit.altitude_km agrees")
    period = 1440.0 / n_rev_day
    row("Orbit", "Orbital period", round(period, 2), "min", "derived", "1440 / mean motion")
    row("Orbit", "Orbits per day", round(n_rev_day, 2), "", "derived", "= mean motion")
    n_rad_s = n_rev_day * 2 * math.pi / 86400
    a = (MU / n_rad_s ** 2) ** (1 / 3)
    row("Orbit", "Semi-major axis (Kepler, from n)", round(a, 1), "km", "derived", "(mu/n^2)^(1/3)",
        "config comment quotes the SGP4/Brouwer value 6868.9 km; altitude above the equatorial radius "
        f"{a - RE:.1f} km is NOT the mean geodetic altitude (Earth is oblate; the orbit is polar)")
    t0 = datetime.fromisoformat(o["t0_epoch"].replace("Z", "+00:00"))
    row("Orbit", "T-0 / TLE epoch", o["t0_epoch"], "UTC", "orbit.yaml", "t0_epoch")
    ra = sun_ra_deg(t0)
    ltan = (12 + (raan - ra) / 15) % 24
    hh, mm = int(ltan), round((ltan % 1) * 60)
    row("Orbit", "LTAN at epoch", f"{hh:02d}:{mm:02d}", "local solar time", "derived",
        "12 h + (RAAN - RA_sun(t0)) / 15", f"RA_sun = {ra:.2f} deg; config comment says ~10:00")
    return dict(period_min=period, n=n_rev_day, a=a, t0=t0)


def stations(t0):
    o = y("orbit.yaml")
    gs = y("planning/ground_stations.yaml")["ground_stations"]
    rf = {g["name"]: g for g in gs}
    for i, s in enumerate(o["ground_stations"]):
        extra = rf.get(s["name"], {})
        row("Ground stations", s["name"], f"{s['lat_deg']:+.3f}, {s['lon_deg']:+.3f}", "lat, lon deg",
            "orbit.yaml", f"ground_stations[{i}]",
            f"mask {s['min_elevation_deg']} deg; "
            + (f"dish {extra.get('antenna_diameter_m')} m, G/T {extra.get('g_t_db')} dB/K "
               f"(planning/ground_stations.yaml)" if extra else "no RF entry in planning/ground_stations.yaml"))
    row("Ground stations", "Number of stations", len(o["ground_stations"]), "", "orbit.yaml", "len(ground_stations)")


def contacts(t0, period_min):
    """48 h contact windows with the simulator's own propagator (as tools/pass_gap_analysis.py)."""
    for pkg in ("smo-common",):
        sys.path.insert(0, str(SIM / "packages" / pkg / "src"))
    from smo_common.orbit.propagator import OrbitPropagator, GroundStation
    o = y("orbit.yaml")
    st = [GroundStation(name=g["name"], lat_deg=g["lat_deg"], lon_deg=g["lon_deg"], alt_km=g["alt_km"],
                        min_elevation_deg=g["min_elevation_deg"]) for g in o["ground_stations"]]
    prop = OrbitPropagator(o["tle_line1"], o["tle_line2"], ground_stations=st,
                           earth_radius_km=o.get("earth_radius_km", 6371.0))
    prop.reset(t0)
    hours = 48.0
    w = prop.contact_windows(duration_s=hours * 3600.0, step_s=10.0)
    days = hours / 24
    src = "derived"
    key = "smo_common OrbitPropagator.contact_windows, 48 h from t0, 10 s step"
    row("Contacts", "Passes, all stations", len(w), "per 48 h", src, key)
    row("Contacts", "Passes per day, all stations", round(len(w) / days, 1), "/day", src, key)
    durs = [x["duration_s"] for x in w]
    row("Contacts", "Pass duration, mean", round(statistics.mean(durs) / 60, 1), "min", src, key)
    row("Contacts", "Pass duration, max", round(max(durs) / 60, 1), "min", src, key)
    row("Contacts", "Pass duration, min", round(min(durs) / 60, 1), "min", src, key)
    ge10 = [x for x in w if x["max_elevation_deg"] >= 10]
    row("Contacts", "Passes with max elevation >= 10 deg", round(len(ge10) / days, 1), "/day", src, key,
        "HIGH rung is ground policy above 10 deg (subsystems/ttc.yaml tm_rate_tiers[2].min_elevation_deg)")
    per: dict[str, list] = {}
    for x in w:
        per.setdefault(x["gs_name"], []).append(x)
    for name, ws in sorted(per.items()):
        d = [x["duration_s"] for x in ws]
        row("Contacts", f"{name}: passes / mean duration", f"{len(ws) / days:.1f} / {statistics.mean(d) / 60:.1f}",
            "per day / min", src, key,
            f"median max elevation {statistics.median(x['max_elevation_deg'] for x in ws):.1f} deg")
    gaps = []
    for a_, b_ in zip(w, w[1:]):
        g = (datetime.fromisoformat(b_["aos"]) - datetime.fromisoformat(a_["los"])).total_seconds() / 60
        if g > 0:
            gaps.append(g)
    row("Contacts", "Gap between contacts, median", round(statistics.median(gaps), 1), "min", src, key)
    row("Contacts", "Gap between contacts, max", round(max(gaps), 1), "min", src, key,
        "config comment (orbit.yaml): 103 passes, median gap 33 min, max 79 min")
    two = [x for x in w if x["gs_name"] in ("Iqaluit", "Troll")]
    row("Contacts", "Passes per 48 h, Iqaluit + Troll only", len(two), "per 48 h", src, key,
        "the two-station LEOP/commissioning network named in the procedures")
    return dict(passes=len(w), mean_min=statistics.mean(durs) / 60)


def power_budget(period_min):
    try:
        out = subprocess.run([sys.executable, str(SIM / "tools" / "power_budget.py"), "--profile", "all",
                              "--report", "json"], cwd=SIM, capture_output=True, text=True, timeout=600)
        d = json.loads(out.stdout)
    except Exception as e:  # pragma: no cover
        row("Power profiles", "power_budget.py failed", str(e)[:80], "", "derived", "")
        return
    key = "sim/tools/power_budget.py --profile all --report json (EOL sizing case)"
    sweep = d["beta_sweep"]
    betas = [s["beta_deg"] for s in sweep]
    ef = [s["eclipse_fraction"] for s in sweep]
    row("Orbit", "Solar beta angle over a year", f"{min(betas):.1f} to {max(betas):.1f}", "deg", "derived", key)
    row("Orbit", "Eclipse fraction over a year", f"{min(ef):.3f} to {max(ef):.3f}", "", "derived", key)
    row("Orbit", "Eclipse duration, min", round(min(ef) * period_min, 1), "min", "derived",
        "eclipse fraction x period", "no eclipse-free season: |beta| never exceeds the SSO shadow limit")
    row("Orbit", "Eclipse duration, max", round(max(ef) * period_min, 1), "min", "derived", "eclipse fraction x period")
    cs = d["contact_stats"]
    row("Contacts", "Contact duty (all stations)", round(cs["contact_duty"] * 100, 1), "% of time", "derived", key)
    row("Contacts", "S-band TX duty incl. auto-TX hold", round(cs["tx_duty_with_hold"] * 100, 1), "% of time",
        "derived", key, f"auto-TX hold {cs['auto_tx_hold_s']:.0f} s per accepted TC")
    for case, profs in d["results"].items():
        for p in profs:
            row("Power profiles", f"{p['profile']} — {case}",
                f"gen {p['gen_avg_w']:.1f} / load {p['load_avg_w']:.1f} / margin {p['margin_w']:+.1f}",
                "W orbit-average", "derived", key,
                f"min SoC {p['soc_min']:.1f} %, margin ratio {p['margin_ratio']:.2f}, load-shed events {p['shed_events']}")
    for s in d.get("sustainable_imaging_duty", []):
        row("Power profiles", f"Sustainable imaging duty — {s['case']}", round(s["design_pct"], 1), "% (at 1.10 margin)",
            "derived", key, f"break-even {s['breakeven_pct']:.1f} %")


def mass_prop():
    p = y("subsystems/prop.yaml")
    a = y("subsystems/aocs.yaml")
    dry = row("Mass and propulsion", "Dry mass (incl. propulsion dry)", p["sc_dry_mass_kg"], "kg",
              "subsystems/prop.yaml", "sc_dry_mass_kg", f"aocs.yaml mass_properties.mass_kg = {a['mass_properties']['mass_kg']}")
    prop = row("Mass and propulsion", "Iodine at BOL", p["propellant_mass_kg"], "kg", "subsystems/prop.yaml", "propellant_mass_kg",
               "iodine gridded-ion thruster since 2026-12-04 (docs/compliance/EOSAT1_IODINE_BASELINE.md)")
    row("Mass and propulsion", "Wet mass at BOL", round(dry + prop, 3), "kg", "derived", "dry + iodine")
    row("Mass and propulsion", "Unusable iodine residual", p["residual_propellant_kg"], "kg", "subsystems/prop.yaml", "residual_propellant_kg")
    row("Mass and propulsion", "Thrust (N1 / LOW)", f"{p['thrust_n']*1e3:.2f} / {p['thrust_low_n']*1e3:.2f}", "mN", "subsystems/prop.yaml", "thrust_n, thrust_low_n")
    row("Mass and propulsion", "Design Isp", p["isp_s"], "s", "subsystems/prop.yaml", "isp_s")
    row("Mass and propulsion", "Firing power (N1 / LOW)", f"{p['firing_power_w']} / {p['firing_power_low_w']}", "W", "subsystems/prop.yaml", "firing_power_w, firing_power_low_w")
    dv = p["isp_s"] * G0 * math.log((dry + prop) / dry)
    row("Mass and propulsion", "Total delta-V capacity (full load)", round(dv, 1), "m/s", "derived",
        "Isp g0 ln(m_wet/m_dry)", "ideal rocket equation; no residuals or start-up losses")
    row("Mass and propulsion", "Firing time per 1 m/s (N1, BOL mass)", round((dry + prop) / p["thrust_n"]), "s", "derived",
        "m_wet / F")


def power_units():
    e = y("subsystems/eps.yaml")
    b = e["battery"]
    row("Battery and bus", "Battery capacity", b["capacity_wh"], "Wh", "subsystems/eps.yaml", "battery.capacity_wh")
    row("Battery and bus", "Battery nominal voltage", b["voltage_nom"], "V", "subsystems/eps.yaml", "battery.voltage_nom")
    v0, v1 = b["soc_0_v"], b["soc_100_v"]
    row("Battery and bus", "Battery open-circuit voltage 0 % / 100 %", f"{v0} / {v1}", "V", "subsystems/eps.yaml",
        "battery.soc_0_v, battery.soc_100_v")
    sim = y("simulation.yaml")
    bp = sim["eps"]["bus_protection"] if "eps" in sim else sim["bus_protection"]

    def soc(v):
        return 100 * (v - v0) / (v1 - v0)
    for k, lbl in (("uv_v", "Under-voltage flag / shed begins"), ("eps_safe_v", "EPS safe mode"),
                   ("aocs_safe_v", "AOCS safe mode"), ("cascade_v", "Under-voltage cascade"),
                   ("ov_v", "Over-voltage flag")):
        if k in bp:
            row("Battery and bus", f"Bus level: {lbl}", bp[k], "V", "simulation.yaml", f"eps.bus_protection.{k}",
                f"= {soc(bp[k]):.1f} % SoC on the linear OCV curve (derived)")
    ls = sim["eps"]["load_shed"]
    row("Battery and bus", "On-board load-shed order", " > ".join(ls["order"]), "", "simulation.yaml", "eps.load_shed.order")
    row("Battery and bus", "On-board load-shed levels", ", ".join(f"{k} {v}" for k, v in ls["levels_v"].items()), "V",
        "simulation.yaml", "eps.load_shed.levels_v")
    row("Battery and bus", "Bus voltage cap", 33.4, "V", "code constant", "eps_basic.BUS_CAP_V",
        "quoted in simulation.yaml and mcs/limits.yaml comments; not a config key")
    G = "Unit powers"
    for k, lbl in (("obc_power_w", "OBC"), ("transponder_rx_power_w", "S-band receiver"),
                   ("transponder_power_w", "S-band transmitter, LOW/SAFE"), ("transponder_hi_power_w", "S-band transmitter, HIGH"),
                   ("payload_power_w", "Payload imaging"), ("payload_standby_power_w", "Payload standby"),
                   ("fpa_cooler_power_w", "FPA cooler")):
        row(G, lbl, e[k], "W", "subsystems/eps.yaml", k)
    t = y("subsystems/tcs.yaml")
    for i, h in enumerate(t["heaters"]):
        row(G, f"Heater: {h['name']}", h["power_w"], "W", "subsystems/tcs.yaml", f"heaters[{i}].power_w",
            f"thermostat on {h['on_temp_c']} / off {h['off_temp_c']} degC")
    a = y("subsystems/aocs.yaml")
    for mode, v in a["control"]["modes"].items():
        row(G, f"AOCS suite in {mode}", v["power_w"], "W", "subsystems/aocs.yaml", f"control.modes.{mode}.power_w",
            f"pointing 1-sigma {v['pointing_sigma_deg']} deg" if "pointing_sigma_deg" in v else "")
    tt = y("subsystems/ttc.yaml")
    row(G, "UHF beacon transmitter (DC)", tt["beacon"]["dc_power_w"], "W", "subsystems/ttc.yaml", "beacon.dc_power_w")
    p = y("subsystems/prop.yaml")
    row(G, "Propulsion power unit, idle", p["ppu_standby_power_w"], "W", "subsystems/prop.yaml", "ppu_standby_power_w")
    row(G, "Iodine reservoir heater", p["reservoir_heater_w"], "W", "subsystems/prop.yaml", "reservoir_heater_w")
    row(G, "Thruster ignition / firing (N1)", f"{p['ignition_power_w']} / {p['firing_power_w']}", "W", "subsystems/prop.yaml", "ignition_power_w, firing_power_w")
    ar = e["solar_panels"]
    tot = sum(v for k, v in ar.items() if k.endswith("_area_m2"))
    row(G, "Solar cell area, body + wings", round(tot, 3), "m^2", "subsystems/eps.yaml", "solar_panels.*_area_m2 (sum)",
        f"wings {ar['wing_py_area_m2'] + ar['wing_my_area_m2']:.2f} m^2; SADA on body Y")


def ttc():
    t = y("subsystems/ttc.yaml")
    G = "TM rate ladder and link"
    for i, r in enumerate(t["tm_rate_tiers"]):
        row(G, f"{r['name']} rung", r["bps"], "bit/s", "subsystems/ttc.yaml", f"tm_rate_tiers[{i}].bps",
            f"{r['modulation']}, {r['coding']}"
            + ("; bootloader / beacon mode only" if r.get("bootloader_only") else "")
            + ("; needs antenna deployed and DOWNLINK mode; ground policy >= %s deg" % r.get("min_elevation_deg")
               if r.get("requires_downlink_mode") else ""))
    row(G, "Default / safe-mode / beacon-mode rung", f"{t['default_tier']} / {t['safe_tier']} / {t['beacon_tier']}", "",
        "subsystems/ttc.yaml", "default_tier, safe_tier, beacon_tier")
    row(G, "TC uplink rate", t["tc_uplink_rate_bps"], "bit/s", "subsystems/ttc.yaml", "tc_uplink_rate_bps")
    row(G, "S-band uplink / downlink", f"{t['ul_freq_mhz']} / {t['dl_freq_mhz']}", "MHz", "subsystems/ttc.yaml", "ul_freq_mhz, dl_freq_mhz")
    row(G, "UHF beacon", f"{t['beacon']['dl_freq_mhz']} MHz, {t['beacon']['bps']} bit/s, {t['beacon']['rf_power_w']} W RF", "",
        "subsystems/ttc.yaml", "beacon.dl_freq_mhz, beacon.bps, beacon.rf_power_w")
    row(G, "S-band EIRP (NOMINAL PA power)", round(t["eirp_dbw"] + t["sc_gain_dbi"], 1), "dBW", "subsystems/ttc.yaml",
        "eirp_dbw + sc_gain_dbi", f"{t['eirp_dbw']} dBW at the antenna port + {t['sc_gain_dbi']} dBi patch; "
        f"reference PA power {t['pa_ref_power_w']} W")
    try:  # the simulator's own link model, as tools/link_budget_ladder.py uses it
        sys.path.insert(0, str(REPO / "sim" / "tools"))
        import link_budget_ladder as lbl
        m = lbl.load_model(CFG)
        st = lbl.load_stations(CFG)
        src = "derived"
        key = "sim/tools/link_budget_ladder.py (TTCBasicModel.link_margin_for), 513 km"
        def marg(i, el, gt):
            return m.link_margin_for(i, lbl.slant_range_km(el, 513.0), el, gs_gt_db=gt)["margin_db"]
        names = [x["name"] for x in m.tiers]
        for tier in ("LOW", "HIGH"):
            i = names.index(tier)
            v = [marg(i, 30.0, gt) for _, gt in st]
            row(G, f"Downlink margin at 30 deg, {tier} rung, five stations", f"{min(v):.1f} to {max(v):.1f}", "dB", src, key)
        worst = min((marg(i, 5.0, gt), n, names[i]) for n, gt in st for i in range(len(names)))
        row(G, "Downlink margin, worst case (5 deg)", round(worst[0], 1), "dB", src, key, f"{worst[2]} at {worst[1]}")
    except Exception as e:  # pragma: no cover
        row(G, "link_budget_ladder failed", str(e)[:80], "", "derived", "")
    pl = y("subsystems/payload.yaml")
    row(G, "Image size", pl["image_size_mb"], "MB", "subsystems/payload.yaml", "image_size_mb",
        "ttc.yaml comment treats it as 4 MiB")
    hi = t["tm_rate_tiers"][-1]["bps"]
    row(G, "Time to dump one image at HIGH", round(pl["image_size_mb"] * 1048576 * 8 / hi, 1), "s", "derived",
        "image_size_mb x 2^20 x 8 / HIGH bps", "excludes framing and coding overhead")
    row(G, "Payload mass memory", pl["total_storage_mb"], "MB", "subsystems/payload.yaml", "total_storage_mb")
    hk = y("telemetry/hk_structures.yaml")["structures"]
    row("Housekeeping", "HK structures defined", len(hk), "", "telemetry/hk_structures.yaml", "structures",
        "; ".join(f"{s['name']} every {s.get('interval_s', '?')} s" for s in hk))
    sim = y("simulation.yaml")
    des = None
    for k in ("default_enabled_sids",):
        des = sim.get(k) or sim.get("housekeeping", {}).get(k)
    if des is not None:
        names = {s["sid"]: s["name"] for s in hk}
        row("Housekeeping", "Reports enabled at application boot", ", ".join(names.get(s, str(s)) for s in des), "",
            "simulation.yaml", "default_enabled_sids")


def aocs():
    a = y("subsystems/aocs.yaml")
    G = "AOCS"
    rw = a["reaction_wheels"]
    row(G, "Reaction wheels", a.get("num_wheels", 4), "", "subsystems/aocs.yaml", "num_wheels")
    row(G, "Wheel speed limit", rw["max_speed_rpm"], "rpm", "subsystems/aocs.yaml", "reaction_wheels.max_speed_rpm")
    row(G, "Wheel bias speed", rw["nominal_speed_rpm"], "rpm", "subsystems/aocs.yaml", "reaction_wheels.nominal_speed_rpm")
    tr = a["control"]["transitions"]
    row(G, "DETUMBLE exit rate", tr["detumble_exit_rate_dps"], "deg/s", "subsystems/aocs.yaml",
        "control.transitions.detumble_exit_rate_dps", f"held {tr['detumble_exit_hold_s']} s")
    row(G, "COARSE_SUN exit Sun error", tr["coarse_sun_error_deg"], "deg", "subsystems/aocs.yaml",
        "control.transitions.coarse_sun_error_deg", f"held {tr['coarse_sun_hold_s']} s")
    m = y("aocs/aocs_mode_codes.yaml")["modes"]
    row(G, "AOCS mode codes", ", ".join(f"{k} {v['name']}" for k, v in m.items()), "", "aocs/aocs_mode_codes.yaml", "modes")


def limits():
    params = {p["id"]: p for p in y("telemetry/parameters.yaml")["parameters"]}
    lim = y("mcs/limits.yaml")["limits"]
    want = ["eps.bat_voltage", "eps.bat_soc", "eps.bat_temp", "eps.bus_voltage", "eps.bat_dod",
            "aocs.att_error", "aocs.rw1_temp", "aocs.rw1_speed", "obdh.temp", "obdh.cpu_load",
            "tcs.temp_battery", "tcs.temp_obc", "tcs.temp_fpa", "ttc.link_margin", "ttc.rssi", "ttc.pa_temp",
            "payload.fpa_temp", "prop.tank_temp"]
    byname = {params[l["param_id"]]["name"]: l for l in lim if l["param_id"] in params}
    for i, n in enumerate(want):
        if n not in byname:
            continue
        l = byname[n]
        p = next(p for p in params.values() if p["name"] == n)
        row("Key limits (MCS)", n + (f" ({p['description']})" if p.get("description") else ""),
            f"yellow {l['yellow_low']}..{l['yellow_high']}; red {l['red_low']}..{l['red_high']}", p.get("units", ""),
            "mcs/limits.yaml", f"limits[param {n}]")
    row("Key limits (MCS)", "Limit entries defined", len(lim), "", "mcs/limits.yaml", "limits")


def cards():
    idx = y("procedures/procedure_index.yaml")["procedures"]
    fam: dict[str, list] = {}
    for p in idx:
        fam.setdefault(p["id"].split("-")[0], []).append(p)
    for f, ps in fam.items():
        act = [p for p in ps if "retired" not in p["name"].lower() and not p.get("retired_to")]
        row("Procedures", f"{f} procedures", f"{len(ps)} ({len(act)} active)", "", "procedures/procedure_index.yaml",
            f"procedures[id={f}-*]")
    row("Procedures", "Total procedures", len(idx), "", "procedures/procedure_index.yaml", "procedures")
    pos = y("mcs/positions.yaml")["positions"]
    row("Positions", "Console positions", len(pos), "", "mcs/positions.yaml", "positions",
        "; ".join(v["display_name"] for v in pos.values()))


def write_md(meta):
    lines = [
        "# Book 2 number log — EOSAT-1 baseline",
        "",
        "Generated by `scripts/number_log.py`. Do not edit by hand: change the script and re-run it.",
        "",
        "## Baseline",
        "",
        f"- C2O commit: **{meta['commit_short']}** (`{meta['commit']}`), branch `{meta['branch']}`, recorded {meta['when']}.",
        f"- Simulator configuration: `sim/configs/eosat1/` at that commit. Working-tree changes under it at generation time: "
        f"{meta['dirty'] or 'none'}.",
        "- Ruling 9 (BRIEF.md): every number in the book comes from this configuration or is computed from it. "
        "When the baseline moves, re-run this script, diff the tables and record the knock-on edits.",
        "- Source paths are relative to `sim/configs/eosat1/`. `derived` rows give the formula or the tool used.",
        "",
    ]
    group = None
    for r in ROWS:
        if r["group"] != group:
            group = r["group"]
            lines += ["", f"## {group}", "", "| Quantity | Value | Unit | Source | Key / formula | Note |", "|---|---|---|---|---|---|"]
        v = fmt(r["value"])
        lines.append("| {} | {} | {} | {} | `{}` | {} |".format(
            r["name"], v, r["unit"], r["source"], r["key"], r["note"].replace("|", "/")))
    lines += ["", "## Notes for chapter authors", "",
              "- Quote the rounded value a reader can use (period 94.5 min, eclipse about 33–35 min) and keep the log value "
              "for checks. Where a value is derived, say so in the text if it matters.",
              "- The voltages are for EOSAT-1's 28.8 V nominal (8-cell) battery; do not carry Book 1's EOSat-3U bus values.",
              "- Contact statistics depend on the station set. LEOP and commissioning cards name Iqaluit and Troll; routine "
              "operations use all five stations.", ""]
    (OPS / "NUMBER_LOG.md").write_text("\n".join(lines), encoding="utf-8")
    (OPS / "numbers.json").write_text(json.dumps(dict(meta=meta, rows=ROWS), indent=1, default=str), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-power", action="store_true", help="skip tools/power_budget.py")
    a = ap.parse_args()
    meta = dict(commit=git("rev-parse", "HEAD"), commit_short=git("rev-parse", "--short", "HEAD"),
                branch=git("branch", "--show-current"),
                dirty=git("status", "--porcelain", "--", "sim/configs/eosat1").replace("\n", "; "),
                when=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    ob = orbit()
    if not a.no_power:
        power_budget(ob["period_min"])
    stations(ob["t0"])
    contacts(ob["t0"], ob["period_min"])
    mass_prop()
    power_units()
    ttc()
    aocs()
    limits()
    cards()
    # stable group order
    order = ["Orbit", "Ground stations", "Contacts", "Mass and propulsion", "Battery and bus", "Unit powers",
             "Power profiles", "TM rate ladder and link", "Housekeeping", "AOCS", "Key limits (MCS)", "Procedures", "Positions"]
    ROWS.sort(key=lambda r: order.index(r["group"]) if r["group"] in order else 99)
    write_md(meta)
    print(f"NUMBER_LOG.md: {len(ROWS)} rows, baseline {meta['commit_short']}")


if __name__ == "__main__":
    main()
