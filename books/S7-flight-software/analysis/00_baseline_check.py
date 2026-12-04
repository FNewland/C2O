#!/usr/bin/env python3
"""S7 Flight Software: Processor and FPGA -- baseline check.

Loads the EOSAT-1 configuration values this volume rests on and computes the
headline numbers, each with an independent check. Writes a JSON summary next to
this script (00_baseline_check.json) and prints a table for NUMBERS.md.

Inputs (all read from sim/configs/eosat1/, never typed in by hand):
  telemetry/hk_structures.yaml   HK structures, parameter pack formats, intervals
  subsystems/obdh.yaml           clock drift, watchdog, CPU baseline
  subsystems/ttc.yaml            TM rate ladder, TC uplink rate
  rfsim.yaml                     TM frame length, RS on/off
  memory/memory_map.yaml         application image size, S6 load limit
  mcs/pus_services.yaml          S15 store capacities, S18/S19 limits
  mission.yaml                   CUC epoch, tick rate
  simulation.yaml                default-enabled SIDs

Constants that are standards facts (CCSDS 133.0-B-2, 132.0-B-3, 232.0-B-4,
231.0-B-4, 301.0-B-4) are named where used.

Stdlib + PyYAML only. Run from anywhere: python3 00_baseline_check.py
"""
from __future__ import annotations

import json
import math
import struct
from datetime import datetime, timedelta
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]                      # .../c2o
CFG = REPO / "sim" / "configs" / "eosat1"


def load(rel: str):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


results: dict[str, dict] = {}


def record(key, value, unit, inputs, check, ok):
    results[key] = {"value": value, "unit": unit, "inputs": inputs,
                    "check": check, "check_passed": bool(ok)}


# ---------------------------------------------------------------------------
# Standards constants (octets)
# ---------------------------------------------------------------------------
PRI_HDR = 6            # CCSDS 133.0-B-2 primary header
TM_SEC_HDR = 3 + 6     # EOSAT-1 tailored PUS TM secondary header: ver/svc/sub + CUC 4+2
TC_SEC_HDR = 3         # EOSAT-1 tailored PUS TC secondary header (no time)
PEC = 2                # packet error control (CRC-16)
SID_FIELD = 2          # tm_builder packs the SID as >H
TC_FRAME_HDR = 5       # CCSDS 232.0-B-4 TC transfer frame primary header
TC_FECF = 2            # CCSDS 232.0-B-4 frame error control field
BCH_INFO, BCH_CW = 7, 8  # CCSDS 231.0-B-4 BCH(63,56) codeblock: 7 info + 1 parity octet
CLTU_START, CLTU_TAIL = 2, 8  # CCSDS 231.0-B-4 start sequence and tail sequence
RS_N, RS_K = 255, 223  # CCSDS 131.0-B-5 Reed-Solomon (255,223)

# ---------------------------------------------------------------------------
# H1  Housekeeping telemetry generation rate and channel load
# ---------------------------------------------------------------------------
hk = load("telemetry/hk_structures.yaml")["structures"]
sim = load("simulation.yaml")
rfsim = load("rfsim.yaml")
ttc = load("subsystems/ttc.yaml")

per_sid = []
for s in hk:
    nbytes = sum(struct.calcsize(">" + p["pack_format"]) for p in s["parameters"])
    pkt = PRI_HDR + TM_SEC_HDR + SID_FIELD + nbytes + PEC
    bps = pkt * 8 / s["interval_s"]
    per_sid.append({"sid": s["sid"], "name": s["name"], "interval_s": s["interval_s"],
                    "param_bytes": nbytes, "packet_octets": pkt, "bps": bps,
                    "pkt_per_s": 1.0 / s["interval_s"]})
hk_bps_all = sum(r["bps"] for r in per_sid)
hk_pps_all = sum(r["pkt_per_s"] for r in per_sid)
enabled = set(sim.get("ttc", {}).get("default_enabled_sids", []) or
              sim.get("default_enabled_sids", []) or [])
if not enabled:   # key lives under a nested block in simulation.yaml
    def _find(d):
        if isinstance(d, dict):
            for k, v in d.items():
                if k == "default_enabled_sids":
                    return v
                r = _find(v)
                if r is not None:
                    return r
        return None
    enabled = set(_find(sim) or [])
hk_bps_boot = sum(r["bps"] for r in per_sid if r["sid"] in enabled)

frame_len = rfsim["ccsds"]["tm_frame_length"]        # 1115 octets
frame_data = frame_len - 8                             # 6 hdr + 2 FECF, no OCF -> 1107 (ttc.yaml "1115/1107")
chan_bps = hk_bps_all * frame_len / frame_data * RS_N / RS_K
tiers = {t["name"]: t["bps"] for t in ttc["tm_rate_tiers"]}
duty = {name: chan_bps / bps for name, bps in tiers.items()}

# Independent route: build every HK packet with the simulator's own TMBuilder
# (sim/packages/smo-common) and measure the octets it actually emits.
import sys
sys.path.insert(0, str(REPO / "sim" / "packages" / "smo-common" / "src"))
try:
    from smo_common.telemetry.tm_builder import TMBuilder
    tb = TMBuilder(apid=1, time_source=lambda: 0.0)   # fixed CUC 0 (J2000), length only
    built_bps = 0.0
    for s in hk:
        struct_ = [(p["param_id"], p["pack_format"], p.get("scale", 1)) for p in s["parameters"]]
        pkt = tb.build_hk_packet(s["sid"], {}, struct_)
        built_bps += len(pkt) * 8 / s["interval_s"]
except Exception as exc:          # simulator package not importable
    built_bps = float("nan")
    print("TMBuilder route unavailable:", exc)
# The configuration's own comments (simulation.yaml l.68, ttc.yaml l.72) state
# 1378.5 bit/s generation, 1588 bit/s channel and 9.9 % LOW duty. Even the
# parameter octets alone (no headers) exceed 1378.5 bit/s, so those comments
# predate growth of the HK structures; they are reported, not used.
stated_gen, stated_chan, stated_duty_low = 1378.5, 1588.0, 0.099
record("H1_hk_generation_bps", round(hk_bps_all, 1), "bit/s",
       "hk_structures.yaml (11 SIDs, pack formats, intervals); 6+9+2+params+2 octets per packet",
       f"simulator TMBuilder emits {built_bps:.1f} bit/s for the same structures; "
       f"config comment's stale {stated_gen} bit/s differs by {hk_bps_all - stated_gen:+.1f}",
       abs(hk_bps_all - built_bps) < 0.05)
record("H1_hk_boot_bps", round(hk_bps_boot, 1), "bit/s",
       f"SIDs enabled at application boot {sorted(enabled)} (simulation.yaml default_enabled_sids)",
       f"channel equivalent {hk_bps_boot*frame_len/frame_data*RS_N/RS_K:.1f} bit/s = "
       f"{100*hk_bps_boot*frame_len/frame_data*RS_N/RS_K/tiers['SAFE']:.1f} % of the SAFE rung: "
       "the boot set just fits 1 kbit/s, any further SID does not",
       hk_bps_boot * frame_len / frame_data * RS_N / RS_K < tiers["SAFE"])
record("H1_hk_channel_bps", round(chan_bps, 1), "bit/s",
       f"x {frame_len}/{frame_data} frame overhead x {RS_N}/{RS_K} RS",
       f"ratio channel/generation {chan_bps/hk_bps_all:.4f} = (1115/1107)(255/223) = "
       f"{frame_len/frame_data*RS_N/RS_K:.4f}; the stale comment's 1588/1378.5 = {stated_chan/stated_gen:.4f} agrees",
       abs(chan_bps / hk_bps_all - stated_chan / stated_gen) < 0.001)
record("H1_duty_LOW", round(100 * duty["LOW"], 2), "% of LOW rung",
       "channel bit/s / 16000", f"HIGH duty {100*duty['HIGH']:.2f} % = LOW duty / 8 "
       f"({100*duty['LOW']/8:.2f} %); stale comment states {100*stated_duty_low:.1f} %",
       abs(duty["HIGH"] - duty["LOW"] / 8) < 1e-9)
record("H1_duty_SAFE", round(100 * duty["SAFE"], 1), "% of SAFE rung",
       "channel bit/s / 1000", "limiting case: >100 % means full HK cannot be carried at SAFE "
       "(O1 Ch. 3: backlog grows and oldest packets drop)", duty["SAFE"] > 1.0)

# ---------------------------------------------------------------------------
# H2  On-board HK store endurance (S15 circular store)
# ---------------------------------------------------------------------------
pus = load("mcs/pus_services.yaml")
stores = {st["name"]: st for st in pus["services"]["s15"]["stores"]} if "services" in pus \
    else {st["name"]: st for st in pus["s15"]["stores"]}
hk_store = stores["HK Store"]
endur_s = hk_store["capacity_packets"] / hk_pps_all
max_pkt = max(r["packet_octets"] for r in per_sid)
bytes_needed = hk_store["capacity_packets"] * max_pkt
orbit_s = 94.49 * 60    # O1 NUMBER_LOG orbital period
record("H2_hk_store_endurance", round(endur_s / 3600, 2), "h",
       f"capacity {hk_store['capacity_packets']} packets / {hk_pps_all:.4f} packets/s (all 11 SIDs)",
       f"= {endur_s/orbit_s:.2f} orbits; byte check: {hk_store['capacity_packets']} x "
       f"{max_pkt} octets = {bytes_needed/2**20:.2f} MiB <= {hk_store['capacity_bytes']/2**20:.0f} MiB partition",
       bytes_needed <= hk_store["capacity_bytes"])

# ---------------------------------------------------------------------------
# H3  On-board time: drift, CUC resolution, CUC roll-over
# ---------------------------------------------------------------------------
obdh = load("subsystems/obdh.yaml")
mission = load("mission.yaml")
ppm = obdh["clock_drift_ppm_nominal"]
sig = obdh["clock_drift_sigma_ppm"]
drift_day = ppm * 1e-6 * 86400
drift_day_3s = (ppm + 3 * sig) * 1e-6 * 86400
t_to_1s_h = 1.0 / (ppm * 1e-6) / 3600
fail_day = obdh["clock_drift_failure_ppm"] * 1e-6 * 86400
res_us = 1e6 / 2**16
epoch = datetime.fromisoformat(mission["time_epoch"])
rollover = epoch + timedelta(seconds=2**32)
rollover_yr_closed = 2**32 / (365.25 * 86400)
record("H3_drift_per_day", round(drift_day, 3), "s/day",
       f"obdh.yaml clock_drift_ppm_nominal = {ppm}",
       "O1 Ch. 3 and obdh.yaml comment say 'about 1 s/day'; manual/04_obdh.md §8.1 says "
       "'< 1 ms/day' (inconsistent, flagged)", 0.9 < drift_day < 1.1)
record("H3_drift_per_day_3sigma", round(drift_day_3s, 3), "s/day",
       f"{ppm} + 3 x {sig} ppm", "upper bound for NOM-008 cadence", drift_day_3s < 2.1)
record("H3_time_to_1s_threshold", round(t_to_1s_h, 1), "h",
       "1 s NOM-008 correction threshold / nominal drift rate",
       f"inverse of H3_drift_per_day x 24 = {24/drift_day:.1f} h", abs(t_to_1s_h - 24 / drift_day) < 1e-6)
record("H3_failed_oscillator_drift", round(fail_day, 1), "s/day",
       f"clock_drift_failure_ppm = {obdh['clock_drift_failure_ppm']}", "O1 Ch. 3 quotes about 43 s/day",
       abs(fail_day - 43.2) < 0.1)
record("H3_cuc_resolution", round(res_us, 3), "us",
       "2-octet fine field, CCSDS 301.0-B-4 CUC", "1/65536 s; O1 Ch. 3 quotes about 15 us", abs(res_us - 15.26) < 0.01)
record("H3_cuc_rollover", rollover.strftime("%Y-%m-%d"), "date",
       f"4-octet coarse field from epoch {mission['time_epoch']}",
       f"closed form 2^32 s = {rollover_yr_closed:.2f} Julian years after 2000 -> {2000 + rollover_yr_closed:.1f}",
       abs((rollover.year + rollover.timetuple().tm_yday / 365.25) - (2000.0 + rollover_yr_closed)) < 0.05)

# ---------------------------------------------------------------------------
# H4  Full application-image upload over S6 (TC[6,2] MEM_LOAD)
# ---------------------------------------------------------------------------
mm = load("memory/memory_map.yaml")
app_a = next(r for r in mm["regions"] if r["name"] == "app_a")
img = app_a["size"]
chunk = mm["limits"]["max_load_bytes"]
n_tc = math.ceil(img / chunk)
app_data = 1 + 4 + chunk          # memory_id u8 + address u32 + data (service_dispatch.py MEM_LOAD)
tc_pkt = PRI_HDR + TC_SEC_HDR + app_data + PEC
tc_frame = TC_FRAME_HDR + tc_pkt + TC_FECF
cltu = CLTU_START + math.ceil(tc_frame / BCH_INFO) * BCH_CW + CLTU_TAIL
up_bps = ttc["tc_uplink_rate_bps"]
t_one = cltu * 8 / up_bps
t_all = n_tc * t_one
t_floor = img * 8 / up_bps
pass_max_s = 514.0     # ttc.yaml comment: 514 s maximum pass
record("H4_mem_load_count", n_tc, "TC[6,2]",
       f"app_a size {img} B / max_load_bytes {chunk}", "exact division check: "
       f"{n_tc} x {chunk} = {n_tc*chunk}", n_tc * chunk == img)
record("H4_cltu_octets", cltu, "octets",
       f"TC packet {tc_pkt} -> frame {tc_frame} -> CLTU (BCH 7/8 + 2 + 8)",
       f"efficiency {img/n_tc/cltu:.3f} payload octets per CLTU octet", 0.75 < img / n_tc / cltu < 0.85)
record("H4_upload_time", round(t_all, 0), "s",
       f"{n_tc} CLTUs x {cltu*8} bit / {up_bps} bit/s, no retransmission, no gaps",
       f"lower bound (raw image at line rate) {t_floor:.0f} s; overhead factor {t_all/t_floor:.3f}; "
       f"= {t_all/pass_max_s:.2f} maximum-length passes of {pass_max_s:.0f} s", t_all > t_floor)

# ---------------------------------------------------------------------------
# H5  Watchdog, CPU and SEU model values (consistency checks)
# ---------------------------------------------------------------------------
tick_hz = mission["network"]["sim_tick_hz"]
wd_s = obdh["watchdog_period_ticks"] / tick_hz
cpu = obdh["cpu_baseline_pct"]
record("H5_watchdog_timeout", wd_s, "s",
       f"watchdog_period_ticks {obdh['watchdog_period_ticks']} / sim_tick_hz {tick_hz}",
       "manual/04_obdh.md §2.2 and §3.4 say 10 s; obdh.yaml gives 30 s (inconsistent, flagged)",
       wd_s == 30.0)
record("H5_cpu_margin_to_yellow", 85.0 - cpu, "percentage points",
       f"cpu_baseline_pct {cpu}; yellow limit 85 % (mcs/limits.yaml via O1 NUMBER_LOG)",
       f"utilisation ratio to yellow {cpu/85:.2f}; ECSS-style 50 % CPU margin at PDR would need "
       f"<= 56.7 % baseline [ASSUMPTION: margin policy set in EOSAT1_EXTENSIONS.md]", cpu <= 85 / 1.5)
seu_per_s = 0.00015      # obdh_basic.py hard-coded per-second SEU probability
seu_day = seu_per_s * 86400
ram_gb = 256 / 1024      # manual/04_obdh.md: 256 MB EDAC RAM
d1_lo, d1_hi = 1 * ram_gb, 10 * ram_gb   # D1 Ch. 12 §12.3.2: 1-10 upsets/day/GB SRAM in LEO
record("H5_seu_rate_model", round(seu_day, 2), "upsets/day",
       "obdh_basic.py seu_prob = 0.00015 * dt (hard-coded, not in YAML)",
       f"D1 range scaled to 256 MB: {d1_lo:.2f}-{d1_hi:.2f}/day; model is "
       f"{seu_day/d1_hi:.0f}x-{seu_day/d1_lo:.0f}x above (flagged; see EXTENSIONS E-6)",
       False)

# ---------------------------------------------------------------------------
# Inventory counts used in the text
# ---------------------------------------------------------------------------
tc = load("commands/tc_catalog.yaml")["commands"]
s19 = load("monitoring/s19_rules.yaml")
s12 = load("monitoring/s12_definitions.yaml")["s12_definitions"]
ev = load("events/event_catalog.yaml")["events"]
rules = s19.get("s19_rules", s19.get("rules", s19.get("event_actions", [])))
n_s8 = sum(1 for c in tc if c.get("service") == 8)
results["inventory"] = {
    "tc_catalog_total": len(tc), "tc_service8": n_s8,
    "s12_definitions": len(s12), "s19_rules": len(rules) if isinstance(rules, list) else None,
    "events": len(ev),
    "obcp_limits": {"max_procedures": pus.get("services", pus)["s18"]["max_procedures"],
                    "max_steps": pus.get("services", pus)["s18"]["max_steps_per_procedure"]},
    "hk_structures": len(per_sid),
}
results["per_sid"] = per_sid

out = HERE / "00_baseline_check.json"
out.write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")

print(f"{'key':32s} {'value':>14s}  unit  | check")
for k, r in results.items():
    if k in ("inventory", "per_sid"):
        continue
    flag = "OK " if r["check_passed"] else "FLAG"
    print(f"{k:32s} {str(r['value']):>14s}  {r['unit']}  [{flag}] {r['check']}")
print("inventory:", json.dumps(results["inventory"]))
for r in per_sid:
    print(f"  SID {r['sid']:2d} {r['name']:20s} {r['packet_octets']:4d} oct / {r['interval_s']:5.1f} s"
          f" = {r['bps']:7.1f} bit/s")
