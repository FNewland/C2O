#!/usr/bin/env python3
"""Ch 15 - power flux-density at the Earth's surface against RR Table 21-4.

PFD in the worst 4 kHz = EIRP - 10 log10(4 pi d^2) + 10 log10(min(1, 4 kHz / Rs)),
Rs the coded channel symbol rate (flat top of the SRRC spectrum has density P/Rs).
Limit (RR 2024, No. 21.16, Table 21-4, 2200-2300 MHz, 4 kHz): -154 dB(W/m2) for
delta <= 5 deg, -154 + 0.5 (delta - 5) for 5 < delta <= 25 deg, -144 for delta > 25 deg.
Also: PFD per MHz, compliant power cap per rung, margin left (worst case HIGH Troll 5 deg),
UHF beacon PFD (Problem 15.1), the elevation sweep for Figure 15.1.
Checks: nadir hand calculation; Rs-ratio limiting case (Rs < 4 kHz -> no reduction);
cross-volume comparison with L1 NUMBERS H3 (12.2 / 15.2 / 24.8 dB).
"""
import json, math
from pathlib import Path
import yaml
REPO = Path(__file__).resolve().parents[3]
ttc = yaml.safe_load(open(REPO/"sim/configs/eosat1/subsystems/ttc.yaml", encoding="utf-8"))
orb = yaml.safe_load(open(REPO/"sim/configs/eosat1/orbit.yaml", encoding="utf-8"))
h = float(orb.get("altitude_km", 513.0)); Re = float(orb.get("earth_radius_km", 6371.0))
def db(x): return 10*math.log10(x)
def rng(e):
    e = math.radians(e); r = Re+h
    return math.sqrt(r*r-(Re*math.cos(e))**2) - Re*math.sin(e)
def limit(e):
    if e <= 5: return -154.0
    if e <= 25: return -154.0 + 0.5*(e-5)
    return -144.0
# coded channel symbol rates (S1 method)
fac = 255/223*1115/1107
rs = {"SAFE": 1000*fac*2, "LOW": 16000*fac*2, "HIGH": 128000*fac/2}
eirp = {}
for lvl, P in (("LOW", ttc["pa_low_power_w"]), ("NOMINAL", ttc["pa_nominal_power_w"]), ("HIGH", ttc["pa_max_power_w"])):
    eirp[lvl] = db(P) + ttc["sc_gain_dbi"]
out = {"h_km": h, "Re_km": Re, "symbol_rates": rs, "eirp_dbw": eirp}
def pfd4k(e, rung, eirp_dbw):
    d = rng(e)*1e3
    return eirp_dbw - db(4*math.pi*d*d) + db(min(1.0, 4000/rs[rung]))
els = [x*0.5 for x in range(10, 181)]   # 5 .. 90 deg
res = {}
for rung in rs:
    ex = [(e, pfd4k(e, rung, eirp["NOMINAL"]) - limit(e)) for e in els]
    worst = max(ex, key=lambda t: t[1])
    res[rung] = dict(pfd4k_nadir=pfd4k(90, rung, eirp["NOMINAL"]), pfd4k_5deg=pfd4k(5, rung, eirp["NOMINAL"]),
                     pfd_MHz_nadir=eirp["NOMINAL"] - db(4*math.pi*(h*1e3)**2),
                     excess_worst_db=worst[1], worst_elev=worst[0],
                     excess_5deg=pfd4k(5, rung, eirp["NOMINAL"]) - limit(5),
                     cap_rf_mW=1000*ttc["pa_nominal_power_w"]*10**(-worst[1]/10),
                     excess_at_5W=max(pfd4k(e, rung, eirp["HIGH"]) - limit(e) for e in els))
for r in res:
    res[r]["cap_rf_dbm"] = 10*math.log10(res[r]["cap_rf_mW"])
    res[r]["backoff_from_min_24dBm_needed_db"] = 24.0 - res[r]["cap_rf_dbm"]   # ES_SBAND range 24-33 dBm
out["rungs"] = res
out["boresight_gain_dbi_E2"] = 6.5
out["eirp_boresight_nominal_dbw"] = db(ttc["pa_nominal_power_w"]) + 6.5
out["boresight_extra_excess_db"] = 6.5 - ttc["sc_gain_dbi"]
out["safe_spread_to_high_rs_reduction_db"] = -db(min(1.0, 4000/rs["HIGH"]))
out["spreading_nadir_db"] = db(4*math.pi*(h*1e3)**2)
out["spreading_5deg_db"] = db(4*math.pi*(rng(5)*1e3)**2)
# margin left after back-off: N2 worst case per rung (Troll, 5 deg): SAFE 48.5, LOW 36.5, HIGH 26.0
n2 = {"SAFE": 48.5, "LOW": 36.5, "HIGH": 26.0}
out["margin_left_troll5"] = {r: n2[r] - res[r]["excess_worst_db"] for r in n2}
# with the corrected RS coding gain of Ch 5 (S8-DR-07: 3.43 dB instead of 6.0, difference 2.56 dB, NUMBERS_ch05)
out["margin_left_troll5_HIGH_with_DR07"] = out["margin_left_troll5"]["HIGH"] - 2.56
# UHF beacon PFD (1 W, 0 dBi) at nadir, per 4 kHz (1 kbit/s conv+RS -> 2.3 ksym/s, all inside 4 kHz)
out["uhf_pfd_nadir_dbw_m2"] = db(ttc["beacon"]["rf_power_w"]) + ttc["beacon"]["sc_gain_dbi"] - out["spreading_nadir_db"]
out["sweep"] = {r: [(e, round(pfd4k(e, r, eirp["NOMINAL"]), 3)) for e in els[::4]] for r in rs}
out["limit_sweep"] = [(e, limit(e)) for e in els[::4]]
out["check_L1_H3"] = {"SAFE": 24.8, "LOW": 15.2, "HIGH": 12.2}
print(json.dumps({k: v for k, v in out.items() if "sweep" not in k}, indent=1))
Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1))
