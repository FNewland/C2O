#!/usr/bin/env python3
"""S7 Ch. 11 -- uplink time and pass count for software patches and full images
(WE11.1, WE11.2; Fig. 11.2).

Inputs (read from files):
  memory/memory_map.yaml   app_a/app_b size, limits.max_load_bytes, max_check_bytes
  mcs/pus_services.yaml    s6.max_dump_bytes
  subsystems/ttc.yaml      tc_uplink_rate_bps, tm_rate_tiers
  rfsim.yaml               TM frame length
  analysis/ch10_contacts.json  pass list (run ch10_contacts.py first)

Standards facts: TC frame header 5 + FECF 2 octets, maximum frame 1024 octets
(CCSDS 232.0-B-4 §4.1); CLTU = 2-octet start + n x 8-octet BCH codeblocks carrying 7
octets each + 8-octet tail (CCSDS 231.0-B-4); EOSAT-1 TC packet = 6 primary + 3
secondary header + application data + 2 CRC (smo_common build_tc_packet);
MEM_LOAD application data = memory id (1) + address (4) + data (service_dispatch.py).

Operating modes compared:
  streamed      COP-1 sequence-controlled service with a sliding window large enough
                that the line never idles: time = sum of CLTU times (H4c);
  stop-and-wait each TC sent only after the TM(1,1) acceptance report of the previous
                one: adds the on-board cycle (up to one 1 s tick) and one TM frame at
                the LOW rung to every TC.
Assumptions: A11.1 60 s of each pass is lost to acquisition and the first commands;
A11.2 an uplink session can use every pass of the network (uplink is not
rung-gated); A11.3 the CLTU acquisition sequence and idle between CLTUs are ignored.
Independent checks: line-rate lower bound (image bits / uplink rate); octet identity
of the CLTU formula against the simulator's own encode_cltu() on a real frame.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"


def load(rel):
    return yaml.safe_load((CFG / rel).read_text(encoding="utf-8"))


mm = load("memory/memory_map.yaml")
svc = load("mcs/pus_services.yaml")["services"]
ttc = load("subsystems/ttc.yaml")
rf = load("rfsim.yaml")["ccsds"]
cont = json.loads((HERE / "ch10_contacts.json").read_text())

out = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": v, "unit": unit, "note": note}


R_UP = ttc["tc_uplink_rate_bps"]
IMG = next(r for r in mm["regions"] if r["name"] == "app_b")["size"]
LMAX = mm["limits"]["max_load_bytes"]
FRAME_MAX = 1024
TC_OVH = 6 + 3 + 2
ML_HDR = 1 + 4
tiers = {t["name"]: t["bps"] for t in ttc["tm_rate_tiers"]}
TM_FRAME = rf["tm_frame_length"]
CADU = 4 + TM_FRAME + 32 * (TM_FRAME // 223)
TICK = 1.0


def cltu_octets(data_len):
    pkt = TC_OVH + ML_HDR + data_len
    frame = 5 + pkt + 2
    assert frame <= FRAME_MAX, (data_len, frame)
    return 2 + math.ceil(frame / 7) * 8 + 8, pkt, frame


def upload(nbytes, L, mode="streamed"):
    n_full, rem = divmod(nbytes, L)
    sizes = [L] * n_full + ([rem] if rem else [])
    t = 0.0
    tot_cltu = 0
    for s in sizes:
        c, _, _ = cltu_octets(s)
        tot_cltu += c
        t += c * 8 / R_UP
        if mode == "stopwait":
            t += TICK + CADU * 8 / tiers["LOW"] + 2 * 513e3 / 299792458
    return len(sizes), tot_cltu, t


# --------------------------------------------- WE11.1 (H4 reproduction)
c512, pkt512, fr512 = cltu_octets(LMAX)
n, tot, t_stream = upload(IMG, LMAX)
_, _, t_sw = upload(IMG, LMAX, "stopwait")
rec("image_bytes", IMG, "octet", "app_b size 0x80000")
rec("max_load", LMAX, "octet", "limits.max_load_bytes")
rec("n_memload", n, "TC", "H4a")
rec("tc_packet_512", pkt512, "octet", "")
rec("tc_frame_512", fr512, "octet", "")
rec("cltu_512", c512, "octet", "H4b")
rec("efficiency_512", round(LMAX / c512, 3), "-", "image octets per CLTU octet")
rec("t_stream_s", round(t_stream, 1), "s", "H4c")
rec("t_line_bound_s", round(IMG * 8 / R_UP, 1), "s", "raw image at line rate")
rec("overhead_factor", round(t_stream / (IMG * 8 / R_UP), 3), "-", "")
rec("t_stopwait_s", round(t_sw, 1), "s", "stop-and-wait on TM(1,1)")
rec("per_tc_stopwait_s", round(t_sw / n, 3), "s", "")

# maximum data that fits one TC frame
L_frame_max = FRAME_MAX - 5 - 2 - TC_OVH - ML_HDR
rec("L_max_frame", L_frame_max, "octet", "1024 - 5 - 2 - 11 - 5")
# BCH-aligned best L: frame length a multiple of 7 wastes no fill
best = None
for L in range(16, L_frame_max + 1):
    c, _, _ = cltu_octets(L)
    eff = L / c
    if best is None or eff > best[1] + 1e-12:
        best = (L, eff, c)
rec("L_best", best[0], "octet", "highest image/CLTU efficiency within one frame")
rec("eff_best", round(best[1], 4), "-", "")
_, _, t_best = upload(IMG, best[0])
rec("t_stream_best_s", round(t_best, 1), "s", "")
rec("eff_at_1001", round(1001 / cltu_octets(1001)[0], 4), "-", "")
sweep = []
for L in (16, 32, 64, 128, 256, 512, 768, 1001):
    nn, _, ts = upload(IMG, L)
    _, _, tw = upload(IMG, L, "stopwait")
    sweep.append({"L": L, "n": nn, "t_stream": ts, "t_stopwait": tw})
rec("sweep", [{k: (round(v, 1) if isinstance(v, float) else v) for k, v in d.items()} for d in sweep], "", "")

# --------------------------------------------- passes
maxpass = cont["routine"]["stats"]["dur_max_s"]
rec("max_pass_s", maxpass, "s", "ch10_contacts.json; ttc.yaml comment says 514 s")
rec("passes_max_stream", round(t_stream / maxpass, 2), "passes", "if every pass were the longest")
rec("passes_514_stream", round(t_stream / 514, 2), "passes", "H4c's 2.49 with the ttc.yaml 514 s")
SETUP = 60.0


def calendar(t_need, net):
    """Walk the pass list from T-0, using (dur - SETUP) of every pass."""
    acc = 0.0
    for i, w in enumerate(sorted(cont[net]["windows"], key=lambda w: w["aos_s"])):
        use = max(0.0, w["dur_s"] - SETUP)
        if acc + use >= t_need:
            t_end = w["aos_s"] + SETUP + (t_need - acc)
            return i + 1, t_end
        acc += use
    return None, None


for net in ("routine", "leop"):
    for mode, tn in (("stream", t_stream), ("stopwait", t_sw)):
        k, tend = calendar(tn, net)
        rec(f"passes_{net}_{mode}", k, "passes", "A11.1 60 s set-up per pass")
        rec(f"elapsed_{net}_{mode}_h", round(tend / 3600, 2), "h", "from T-0 to last octet")

# --------------------------------------------- small patch (4 kB)
for nb in (4096,):
    nn, tt, ts = upload(nb, LMAX)
    _, _, tw = upload(nb, LMAX, "stopwait")
    rec(f"patch_{nb}_n", nn, "TC", "")
    rec(f"patch_{nb}_stream_s", round(ts, 2), "s", "")
    rec(f"patch_{nb}_stopwait_s", round(tw, 2), "s", "")

# --------------------------------------------- verification of the loaded image
max_check = mm["limits"]["max_check_bytes"]
U16 = 0xFFFF
rec("max_check_bytes", max_check, "octet", "memory_map.yaml limits")
rec("check_len_field_max", U16, "octet", "TC(6,9) length is uint16 (service_dispatch.py)")
n_checks = math.ceil(IMG / 32768)
rec("checks_needed_32k", n_checks, "TC(6,9)", "32 KiB slices, each representable in uint16")
rec("dump_limit_memmap", mm["limits"]["max_dump_bytes"], "octet", "memory_map.yaml")
rec("dump_limit_pus", svc["s6"]["max_dump_bytes"], "octet", "pus_services.yaml s6")
n_dumps = math.ceil(IMG / mm["limits"]["max_dump_bytes"])
dump_pkt = 6 + 9 + 4 + 2 + mm["limits"]["max_dump_bytes"] + 2   # TM(6,6): addr + len + data
info = (TM_FRAME - 8) / CADU
t_dump_low = n_dumps * dump_pkt / (tiers["LOW"] / 8 * info)
t_dump_high = n_dumps * dump_pkt / (tiers["HIGH"] / 8 * info)
rec("dumps_full_image", n_dumps, "TM(6,6)", "")
rec("dump_time_low_s", round(t_dump_low, 1), "s", "whole image read back at LOW")
rec("dump_time_high_s", round(t_dump_high, 1), "s", "at HIGH")
# CRC-16 undetected-error probability for random corruption
rec("crc16_undetected", float(f"{2**-16:.3g}"), "-", "random error pattern")
rec("crc32_undetected", float(f"{2**-32:.3g}"), "-", "")

_, _, t_sw_best = upload(IMG, best[0], "stopwait")
rec("t_stopwait_best_s", round(t_sw_best, 1), "s", "stop-and-wait at the best length")
rec("stopwait_gain_best_pct", round((1 - t_sw_best / t_sw) * 100, 1), "%", "vs 512")
rec("stream_gain_best_pct", round((1 - t_best / t_stream) * 100, 2), "%", "vs 512")
rec("stopwait_penalty_per_tc_s", round(t_sw / n - c512 * 8 / R_UP, 3), "s", "")
rec("stopwait_penalty_total_s", round(t_sw - t_stream, 1), "s", "")
TICK = 0.1
_, _, t_sw10 = upload(IMG, LMAX, "stopwait")
TICK = 1.0
rec("p7_stopwait_10Hz_s", round(t_sw10, 0), "s", "0.1 s processing cycle")

# --------------------------------------------- problem 5: CFDP file-data PDUs
PDU_OVH = 16          # [ASSUMPTION stated in the problem] PDU header + offset
SP_HDR = 6            # space packet primary header, no PUS header, no CRC
seg = FRAME_MAX - 5 - 2 - SP_HDR - PDU_OVH
n_pdu = math.ceil(IMG / seg)
fr = 5 + SP_HDR + PDU_OVH + seg + 2
cl = 2 + math.ceil(fr / 7) * 8 + 8
last = IMG - (n_pdu - 1) * seg
fr_last = 5 + SP_HDR + PDU_OVH + last + 2
cl_last = 2 + math.ceil(fr_last / 7) * 8 + 8
t_cfdp = ((n_pdu - 1) * cl + cl_last) * 8 / R_UP
rec("p5_cfdp_segment", seg, "octet", "file octets per PDU in a 1024-octet frame")
rec("p5_cfdp_pdus", n_pdu, "PDU", "")
rec("p5_cfdp_time_s", round(t_cfdp, 1), "s", "streamed, no retransmission")
rec("p5_memload_best_s", round(t_best, 1), "s", "")

# --------------------------------------------- independent octet check
sys.path.insert(0, str(REPO / "sim" / "packages" / "smo-rfsim" / "src"))
sys.path.insert(0, str(REPO / "sim" / "packages" / "smo-common" / "src"))
try:
    from smo_rfsim.ccsds.tc_cltu import encode_cltu
    from smo_common.protocol.ecss_packet import build_tc_packet
    app = bytes([0]) + (0x00180000).to_bytes(4, "big") + bytes(LMAX)
    pkt = build_tc_packet(apid=1, service=6, subtype=2, data=app)
    frame = bytes(5) + pkt + bytes(2)           # header/FECF content irrelevant to length
    cl = encode_cltu(frame)
    rec("sim_cltu_len", len(cl), "octet", "simulator encode_cltu on a 512-octet MEM_LOAD")
    rec("sim_pkt_len", len(pkt), "octet", "simulator build_tc_packet")
except Exception as exc:  # pragma: no cover
    rec("sim_cltu_len", f"unavailable: {exc}", "", "")

(HERE / "ch11_patch_uplink.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(f"{k:28s} {v['value']!s:>12} {v['unit']:10s} {v['note']}")
