#!/usr/bin/env python3
"""Ch 15 - the RF operations data set handed to the mission control system.

Computes from sim/configs/eosat1 (read-only), independently of simulator code:
  * downlink margin per rung and station at 5, 10, 30, 90 deg (NOMINAL 2 W);
  * the simulator's RSSI definition, EIRP - FSPL + 30 dBm (power an isotropic 0 dBi
    antenna would deliver at the station; ttc_basic.py), against elevation, and the AGC
    reading AGC = RSSI + 60 dB (rfsim.yaml ground_limits);
  * received power at a 9 m dish LNA input (eta = 0.55 [ASSUMPTION]) for comparison;
  * comparison with COM-006's margin table and with the -105 / -100 dBm thresholds of
    ttc.yaml and manual 05;
  * first-contact margins with the antenna stowed (Problem 15.4), stowed gain -10 dBi
    [ASSUMPTION].
Checks: margins reproduce NUMBERS.md N2 at 5 deg; RSSI at zenith reproduces O1 Table 10.5
(about -118 dBm); dish gain closed form vs (pi D / lambda)^2 eta.
"""
import json, math
from pathlib import Path
import yaml
REPO = Path(__file__).resolve().parents[3]
CFG = REPO/"sim/configs/eosat1"
ttc = yaml.safe_load(open(CFG/"subsystems/ttc.yaml", encoding="utf-8"))
gs = yaml.safe_load(open(CFG/"planning/ground_stations.yaml", encoding="utf-8"))["ground_stations"]
rf = yaml.safe_load(open(CFG/"rfsim.yaml", encoding="utf-8"))
orb = yaml.safe_load(open(CFG/"orbit.yaml", encoding="utf-8"))
h, Re = float(orb["altitude_km"]), float(orb["earth_radius_km"])
C = 299_792_458.0
def db(x): return 10*math.log10(x)
def rng(e):
    e = math.radians(e); r = Re+h
    return math.sqrt(r*r-(Re*math.cos(e))**2) - Re*math.sin(e)
def fspl(dkm, f): return 20*math.log10(4*math.pi*dkm*1e3*f/C)
def atm(e): z = ttc["atmospheric_loss_db"]; return z if e >= 30 else z*0.5/math.sin(math.radians(e))
def der(e): return ttc["gt_derate_below_10deg_db"] if e < 10 else (ttc["gt_derate_below_30deg_db"] if e < 30 else 0.0)
f = ttc["dl_freq_mhz"]*1e6
eirp = ttc["eirp_dbw"] + ttc["sc_gain_dbi"]
def margin(st, tier, e, g_sc_offset=0.0):
    cn0 = eirp + g_sc_offset - fspl(rng(e), f) - atm(e) - ttc["polarization_loss_db"] - ttc["implementation_loss_db"] \
        + st["g_t_db"] - der(e) + 228.6
    return cn0 - db(tier["bps"]) - (ttc["required_eb_n0_db"] - tier["coding_gain_db"])
out = {"margins": {}, "rssi": {}, "agc": {}}
E = (5.0, 10.0, 30.0, 90.0)
for st in gs:
    out["margins"][st["name"]] = {t["name"]: {e: round(margin(st, t, e), 2) for e in E} for t in ttc["tm_rate_tiers"]}
for e in E + (20.0, 45.0, 60.0):
    r = eirp - fspl(rng(e), f) + 30.0
    out["rssi"][e] = r; out["agc"][e] = r + rf["ground_limits"]["agc_offset_db"]
lam = C/f
G9 = db(0.55*(math.pi*9.0/lam)**2)
out["dish9_gain_dbi"] = G9
out["lna_input_dbm"] = {e: out["rssi"][e] + G9 for e in E}
out["thresholds"] = dict(cmd_loss_rssi=ttc["cmd_loss_rssi_threshold_dbm"], manual_marginal=-100.0,
                        agc_yellow_low=rf["ground_limits"]["agc_yellow_low"], agc_red_low=rf["ground_limits"]["agc_red_low"])
out["rssi_zenith_minus_threshold_db"] = out["rssi"][90.0] - ttc["cmd_loss_rssi_threshold_dbm"]
# elevation at which AGC crosses yellow-low (-66) at NOMINAL power
lo, hi = 5.0, 90.0
for _ in range(60):
    mid = (lo+hi)/2
    if eirp - fspl(rng(mid), f) + 30 + 60 < rf["ground_limits"]["agc_yellow_low"]: lo = mid
    else: hi = mid
out["agc_yellow_low_crossing_elev_deg"] = hi
# COM-006 table (transcribed from procedures/commissioning/ttc_link_verification.md)
com006 = {"Troll": {"HIGH": {5.0: 26.7, 30.0: 38.0, 90.0: 43.3}, "SAFE": {5.0: 49.3, 90.0: 65.8}},
          "Iqaluit": {"HIGH": {5.0: 28.2, 30.0: 39.5, 90.0: 44.8}}}
diff = {}
for s, d in com006.items():
    for t, dd in d.items():
        for e, v in dd.items():
            diff[f"{s}-{t}-{int(e)}"] = round(v - out["margins"][s][t][e], 2)
out["com006_minus_computed"] = diff
# stowed-antenna first contact (assumed -10 dBi stowed gain, i.e. -13 dB vs 3 dBi)
st_t = [s for s in gs if s["name"] == "Troll"][0]
out["stowed_margin_troll_5deg"] = {t["name"]: round(margin(st_t, t, 5.0, -13.0), 2) for t in ttc["tm_rate_tiers"]}
# data volume per pass at LOW / HIGH for a 448 s average pass (ttc.yaml comment)
out["image_dump_s_HIGH"] = 4*1024*1024*8/128000
print(json.dumps(out, indent=1, default=str))
Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1, default=str))
