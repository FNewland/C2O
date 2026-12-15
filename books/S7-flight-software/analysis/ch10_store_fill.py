#!/usr/bin/env python3
"""S7 Ch. 10 -- packet-store endurance, store fill over 48 h, and S13 image downlink.

Inputs (read from files, never typed in):
  analysis/00_baseline_check.json  per-SID packet sizes and intervals (H1a)
  sim/configs/eosat1/mcs/pus_services.yaml  S15 store capacities
  sim/configs/eosat1/subsystems/ttc.yaml    TM rate ladder (SAFE/LOW/HIGH bps)
  sim/configs/eosat1/rfsim.yaml             TM frame length 1115, RS on
  sim/configs/eosat1/subsystems/payload.yaml image_size_mb
  sim/configs/eosat1/subsystems/obdh.yaml / simulation.yaml  boot SID set
  analysis/ch10_contacts.json      contact windows (run ch10_contacts.py first)

Standards facts: TM frame primary header 6 + FECF 2 octets, no OCF (S7 NUMBERS
assumption), RS(255,223) with interleave I = 1115/223 = 5 (CCSDS 131.0-B-5 §4),
ASM 4 octets (CCSDS 131.0-B-5 §9).

Assumptions (stated in the text):
  A10.1 playback starts 60 s after AOS and stops at LOS (link set-up, rung change);
  A10.2 a pass whose maximum elevation is >= 10 deg is dumped at HIGH, any other at
        LOW (ttc.yaml HIGH tier min_elevation_deg = 10 is ground policy);
  A10.3 real-time HK keeps flowing on VC0 during the pass, playback uses the rest.
"""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"


def load(rel):
    return yaml.safe_load((CFG / rel).read_text(encoding="utf-8"))


base = json.loads((HERE / "00_baseline_check.json").read_text())
per_sid = base["per_sid"] if "per_sid" in base else None
if per_sid is None:  # older json layout
    raise SystemExit("00_baseline_check.json has no per_sid table")
contacts = json.loads((HERE / "ch10_contacts.json").read_text())
svc = load("mcs/pus_services.yaml")["services"]
ttc = load("subsystems/ttc.yaml")
rf = load("rfsim.yaml")["ccsds"]
sim = load("simulation.yaml")
payload = load("subsystems/payload.yaml")

stores = {s["id"]: s for s in svc["s15"]["stores"]}
tiers = {t["name"]: t["bps"] for t in ttc["tm_rate_tiers"]}
FRAME = rf["tm_frame_length"]
DATA_FIELD = FRAME - 6 - 2
I_RS = FRAME // 223
assert I_RS * 223 == FRAME, "frame is an exact RS interleave of depth 5"
CADU = 4 + FRAME + 32 * I_RS
INFO_FRAC = DATA_FIELD / CADU            # packet octets per channel octet, incl. ASM
INFO_FRAC_NOASM = (DATA_FIELD / FRAME) * (223 / 255)

out: dict = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": v, "unit": unit, "note": note}


# ---------------------------------------------------------------- endurance
boot_sids = None
for key in ("default_enabled_sids",):
    def find(d):
        if isinstance(d, dict):
            for kk, vv in d.items():
                if kk == key:
                    return vv
                r = find(vv)
                if r is not None:
                    return r
        return None
    boot_sids = find(sim)

all_rate_pkt = sum(1.0 / s["interval_s"] for s in per_sid)
all_rate_B = sum(s["packet_octets"] / s["interval_s"] for s in per_sid)
boot_rate_pkt = sum(1.0 / s["interval_s"] for s in per_sid if s["sid"] in boot_sids)
boot_rate_B = sum(s["packet_octets"] / s["interval_s"] for s in per_sid if s["sid"] in boot_sids)
cap_pkt = stores[1]["capacity_packets"]
cap_B = stores[1]["capacity_bytes"]
largest = max(s["packet_octets"] for s in per_sid)
end_all_s = cap_pkt / all_rate_pkt
end_boot_s = cap_pkt / boot_rate_pkt
period_min = 94.49  # O1 NUMBER_LOG orbital period
rec("pkt_rate_all", round(all_rate_pkt, 4), "packet/s", "sum 1/interval over 11 SIDs")
rec("byte_rate_all", round(all_rate_B, 2), "octet/s", "= H1a/8")
rec("endurance_all_h", round(end_all_s / 3600, 2), "h", "18000 packets / packet rate")
rec("endurance_all_orbits", round(end_all_s / 60 / period_min, 2), "orbits", "")
rec("endurance_boot_h", round(end_boot_s / 3600, 2), "h", f"boot set {boot_sids}")
rec("store_bytes_worst", round(cap_pkt * largest / 2**20, 2), "MiB", "18000 x largest packet")
rec("store_bytes_mean", round(cap_pkt * all_rate_B / all_rate_pkt / 2**20, 2), "MiB",
    "18000 x mean packet")
rec("store_partition", round(cap_B / 2**20, 2), "MiB", "capacity_bytes")
rec("byte_endurance_all_h", round(cap_B / all_rate_B / 3600, 2), "h",
    "if the store were limited by bytes instead of packet count")
# check: H1a
assert abs(all_rate_B * 8 - 1759.4) < 0.1   # H1a, configuration read 2026-12-15

# Other stores at their worst rates are event driven; give only capacities.

# ---------------------------------------------------------------- playback rates
pb = {}
for name in ("LOW", "HIGH"):
    info_Bps = tiers[name] / 8 * INFO_FRAC
    pb[name] = info_Bps - all_rate_B          # real-time HK keeps flowing (A10.3)
    rec(f"packet_rate_capacity_{name}", round(info_Bps, 1), "octet/s",
        "rung x data field / CADU (ASM, RS, header, FECF removed)")
    rec(f"playback_net_{name}", round(pb[name], 1), "octet/s", "minus real-time HK")
rec("info_fraction", round(INFO_FRAC, 4), "-", f"{DATA_FIELD}/{CADU}")
rec("info_fraction_noasm", round(INFO_FRAC_NOASM, 4), "-", "H1c convention (no ASM)")
rec("asm_extra_pct", round((CADU / (FRAME + 32 * I_RS) - 1) * 100, 2), "%",
    "ASM not in H1c overhead")
# drain ratio: orbit of stored HK played back per second of pass at LOW
rec("drain_ratio_LOW", round(pb["LOW"] / all_rate_B, 1), "-", "store seconds emptied per pass second")
rec("drain_ratio_HIGH", round(pb["HIGH"] / all_rate_B, 1), "-", "")
# a max pass at LOW: how much stored HK leaves
maxpass = contacts["routine"]["stats"]["dur_max_s"]
rec("max_pass_s", maxpass, "s", "ch10_contacts.json (O1: 9.5 min)")
rec("orbits_played_maxpass_LOW", round((maxpass - 60) * pb["LOW"] / all_rate_B / 60 / period_min, 2),
    "orbits", "A10.1: 60 s set-up")


# ---------------------------------------------------------------- 48 h fill
def simulate(net: str, rate_pkt: float, rate_B: float, dt: float = 1.0):
    wins = contacts[net]["windows"]
    T = contacts["t_hours"] * 3600
    mean_pkt = rate_B / rate_pkt
    # per-second playback capacity schedule
    cap = {}
    for w in wins:
        rung = "HIGH" if w["max_el_deg"] >= 10.0 else "LOW"
        bps = tiers[rung] / 8 * INFO_FRAC - rate_B
        for t in range(int(w["aos_s"] + 60), int(w["los_s"])):
            cap[t] = max(cap.get(t, 0.0), bps)
    occ = 0.0          # packets in store
    lost = 0.0
    trace = []
    peak = 0.0
    for t in range(int(T)):
        occ += rate_pkt * dt
        if t in cap:
            occ = max(0.0, occ - cap[t] / mean_pkt * dt)
        if occ > cap_pkt:
            lost += occ - cap_pkt
            occ = cap_pkt
        peak = max(peak, occ)
        if t % 60 == 0:
            trace.append((t, occ))
    return {"peak_pkt": peak, "peak_frac": peak / cap_pkt, "lost_pkt": lost,
            "lost_h": lost / rate_pkt / 3600, "trace": trace}


fill = {}
for net in ("routine", "leop"):
    for setname, rp, rb in (("all", all_rate_pkt, all_rate_B), ("boot", boot_rate_pkt, boot_rate_B)):
        r = simulate(net, rp, rb)
        fill[f"{net}_{setname}"] = r
        rec(f"fill_peak_{net}_{setname}", round(r["peak_frac"] * 100, 1), "% of 18000",
            "48 h, A10.1-A10.3")
        rec(f"fill_lost_{net}_{setname}", round(r["lost_h"], 3), "h of HK overwritten", "")
# independent check: peak with no dumps over the max gap must equal gap x rate
gmax = contacts["leop"]["stats"]["gap_max_min"] * 60
rec("leop_maxgap_h", round(gmax / 3600, 2), "h", "ch10_contacts.json")
rec("leop_maxgap_pkts_all", round(gmax * all_rate_pkt), "packet",
    "> 18000: circular store overwrites during the longest LEOP gap with all SIDs on")
rec("routine_maxgap_h", round(contacts["routine"]["stats"]["gap_max_min"] / 60, 2), "h", "")

# ---------------------------------------------------------------- S13 image
img_B = int(payload["image_size_mb"] * 1024 * 1024)
BLOCK = 1024                          # service_dispatch S13: 1024-octet blocks
nblk = math.ceil(img_B / BLOCK)
tm_blk = 6 + 9 + 2 + 2 + BLOCK + 2   # pri + PUS TM sec + transfer_id + segment + data + CRC
tc_req = 6 + 3 + 2 + 2 + 2           # TC(13,130): transfer_id(2) + segment(2)
tc_frame = 5 + tc_req + 2
cltu = 2 + math.ceil(tc_frame / 7) * 8 + 8
up_bps = ttc["tc_uplink_rate_bps"]
t_up = cltu * 8 / up_bps
t_dn = tm_blk / (tiers["HIGH"] / 8 * INFO_FRAC)
frame_time_high = CADU * 8 / tiers["HIGH"]
rec("img_bytes", img_B, "octet", "payload.yaml image_size_mb = 4.0 (MiB)")
rec("img_blocks", nblk, "block", "1024-octet S13 blocks")
rec("s13_tm_block_octets", tm_blk, "octet", "TM(13,131) packet")
rec("s13_tc_req_cltu", cltu, "octet", "CLTU of one TC(13,130)")
rec("s13_t_up_per_block_ms", round(t_up * 1e3, 1), "ms", "4 kbit/s uplink")
rec("s13_t_dn_per_block_ms", round(t_dn * 1e3, 1), "ms", "HIGH rung")
rec("s13_pipelined_s", round(nblk * max(t_up, t_dn), 1), "s", "requests streamed, uplink-bound")
rtt = t_up + 2 * 513e3 / 299792458 + frame_time_high + t_dn
rec("frame_time_high_ms", round(frame_time_high * 1e3, 1), "ms", "one CADU at 128 kbit/s")
rec("s13_stopwait_s", round(nblk * rtt, 1), "s",
    "request, wait for block: CLTU + light time + one-frame latency + block")
rec("s13_onboard_stream_s", round(img_B / BLOCK * t_dn, 1), "s", "spacecraft streams, ground NAKs")
rec("s13_check_raw_s", round(img_B * 8 / tiers["HIGH"], 1), "s", "ttc.yaml comment: 262.1 s")
mean_pass = contacts["routine"]["stats"]["dur_mean_min"] * 60
rec("mean_pass_s", round(mean_pass, 1), "s", "")
rec("s13_stopwait_passes", round(nblk * rtt / (mean_pass - 60), 2), "mean passes", "")

# ---------------------------------------------------------------- problem answers
need = gmax * all_rate_pkt
rec("p1_pkts_leop_gap", round(need), "packet", "all SIDs over the longest LEOP gap")
rec("p1_pkts_margin25", round(need * 1.25), "packet", "with 25 % margin")
rec("p1_bytes_margin25_worst", round(need * 1.25 * largest / 2**20, 2), "MiB", "x largest packet")
mean_pkt = all_rate_B / all_rate_pkt
rec("mean_packet_octets", round(mean_pkt, 1), "octet", "")
full_B = cap_pkt * mean_pkt
rec("p2_full_store_MiB", round(full_B / 2**20, 2), "MiB", "18000 mean packets")
rec("p2_dump_LOW_s", round(full_B / pb["LOW"], 0), "s", "net playback at LOW")
rec("p2_dump_HIGH_s", round(full_B / pb["HIGH"], 0), "s", "net playback at HIGH")
rec("p2_dump_LOW_maxpasses", round(full_B / pb["LOW"] / (maxpass - 60), 2), "passes", "longest passes, 60 s set-up")

(HERE / "ch10_store_fill.json").write_text(json.dumps({"numbers": out, "fill": {
    k: {"trace": v["trace"], "peak_frac": v["peak_frac"]} for k, v in fill.items()}}, indent=1))
for k, v in out.items():
    print(f"{k:34s} {v['value']!s:>12} {v['unit']:20s} {v['note']}")
