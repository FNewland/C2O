#!/usr/bin/env python3
"""Ch. 5 -- the space link seen from software: octet-exact encodings and budgets.

What it computes (every number quoted in chapter 5):
  WE5.1  TC[17,1] built by hand: space packet -> TC transfer frame (CCSDS 232.0-B-4)
         -> CLTU (CCSDS 231.0-B-4), octet by octet. Second routes:
           (a) the packet octets are rebuilt with the simulator's own build_tc_packet;
           (b) every CCSDS BCH codeword is checked by polynomial division by g(x)
               (the uncomplemented codeword must leave remainder 0);
           (c) the simulator's encode_cltu() is run on the same frame and the
               differences are listed (it complements no parity bits and sets the
               filler bit; it is also fed the bare packet, not a frame, by the bridge).
  WE5.2  HK channel budget: packet -> frame -> RS(255,223) interleave 5 -> CADU (ASM),
         with and without the 4-octet OCF; duty on each rung. Second route: the
         overhead-ratio identity and a frame-count method (frames per second x CADU bits).
  WE5.3  Boot set (SIDs 1, 11) on the SAFE rung, with and without ASM; frame period.
  5.4    FOP-1 window needed to keep the uplink busy, per TM rung (CLCW cadence).
  5.6    Largest MEM_LOAD that fits one TC frame; CLTU of a maximum frame.
  Probs  TM[3,25] SID 11 hex dump for decoding; the simulator's FHP constants.

Inputs (read, never typed): rfsim.yaml, subsystems/ttc.yaml, mission.yaml,
telemetry/hk_structures.yaml, simulation.yaml, memory/memory_map.yaml.
Standards constants are named where used.

Run: python3 ch05_link_overheads.py   -> ch05_link_overheads.json
"""
from __future__ import annotations

import json
import math
import struct
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
sys.path.insert(0, str(REPO / "sim/packages/smo-common/src"))
sys.path.insert(0, str(REPO / "sim/packages/smo-rfsim/src"))


def load(rel):
    return yaml.safe_load((CFG / rel).read_text(encoding="utf-8"))


R: dict = {}

# ---------------------------------------------------------------- standards constants
PRI = 6                 # CCSDS 133.0-B-2 primary header
TM_SEC = 9              # EOSAT-1 tailored PUS TM secondary header (3 + CUC 4+2)
TC_SEC = 3              # EOSAT-1 tailored PUS TC secondary header
PEC = 2                 # CRC-16 packet error control
TF_TC_HDR = 5           # CCSDS 232.0-B-4 TC frame primary header
TF_TC_FECF = 2          # CCSDS 232.0-B-4 frame error control field
TF_TC_MAX = 1024        # CCSDS 232.0-B-4 maximum TC frame length
TF_TM_HDR = 6           # CCSDS 132.0-B-3 TM frame primary header
TF_TM_FECF = 2
OCF = 4                 # CCSDS 132.0-B-3 operational control field (CLCW)
ASM = 4                 # CCSDS 131.0-B-5 attached sync marker 0x1ACFFC1D
RS_N, RS_K = 255, 223   # CCSDS 131.0-B-5
BCH_K, BCH_N = 7, 8     # CCSDS 231.0-B-4 codeblock octets
START = bytes.fromhex("EB90")                  # CCSDS 231.0-B-4 start sequence
TAIL = bytes.fromhex("C5C5C5C5C5C5C579")       # CCSDS 231.0-B-4 tail sequence
FILL = 0x55                                    # alternating 0/1 starting with 0
G_TAPS = 0x45                                  # g(x)=x^7+x^6+x^2+1 without x^7


def crc16(data: bytes) -> int:
    """CRC-16, poly 0x1021, preset 0xFFFF (CCSDS 132.0/232.0 FECF; ECSS PEC)."""
    c = 0xFFFF
    for b in data:
        c ^= b << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021) if c & 0x8000 else (c << 1)
            c &= 0xFFFF
    return c


# ---------------------------------------------------------------- WE5.1 packet
mission = load("mission.yaml")
rfsim = load("rfsim.yaml")
APID = mission["spacecraft_apid"]              # 1
SCID = rfsim["ccsds"]["scid"]                  # 1
SEQ = 1                                        # first TC of a pass [ASSUMPTION]

def tc_packet(apid, seq, svc, sub, data=b""):
    sec = bytes([0x20, svc, sub])             # EOSAT-1: PUS version 2, ack flags 0
    body = sec + data
    plen = len(body) + PEC - 1                # CCSDS: octets after primary header - 1
    w0 = (0 << 13) | (1 << 12) | (1 << 11) | (apid & 0x7FF)
    w1 = (0b11 << 14) | (seq & 0x3FFF)
    pkt = struct.pack(">HHH", w0, w1, plen) + body
    return pkt + struct.pack(">H", crc16(pkt))

pkt = tc_packet(APID, SEQ, 17, 1)
from smo_common.protocol.ecss_packet import build_tc_packet  # noqa: E402
pkt_sim = build_tc_packet(APID, 17, 1, b"", seq_count=SEQ)
# the simulator sets sequence flags 0b11 too; compare octet for octet
R["we51_packet_hex"] = pkt.hex(" ").upper()
R["we51_packet_octets"] = len(pkt)
R["we51_packet_matches_sim"] = pkt == pkt_sim
R["we51_packet_data_length_field"] = struct.unpack(">H", pkt[4:6])[0]
R["we51_packet_crc"] = f"0x{struct.unpack('>H', pkt[-2:])[0]:04X}"

# ---------------------------------------------------------------- WE5.1 TC frame
VCID = 0
NS = 0              # frame sequence number N(S) of a Type-AD frame [ASSUMPTION: first frame]

def tc_frame(scid, vcid, ns, data, bypass=0, ctrl=0):
    flen = TF_TC_HDR + len(data) + TF_TC_FECF
    w0 = (0 << 14) | (bypass << 13) | (ctrl << 12) | (0 << 10) | (scid & 0x3FF)
    w1 = ((vcid & 0x3F) << 10) | ((flen - 1) & 0x3FF)
    hdr = struct.pack(">HHB", w0, w1, ns & 0xFF)
    f = hdr + data
    return f + struct.pack(">H", crc16(f))

frame_ad = tc_frame(SCID, VCID, NS, pkt, bypass=0)
frame_bd = tc_frame(SCID, VCID, 0, pkt, bypass=1)
R["we51_frame_AD_hex"] = frame_ad.hex(" ").upper()
R["we51_frame_BD_hex"] = frame_bd.hex(" ").upper()
R["we51_frame_octets"] = len(frame_ad)
R["we51_frame_length_field"] = struct.unpack(">H", frame_ad[2:4])[0] & 0x3FF

# ---------------------------------------------------------------- WE5.1 CLTU (CCSDS)
def lfsr_rem(d7):
    sr = 0
    for byte in d7:
        for k in range(7, -1, -1):
            fb = ((byte >> k) & 1) ^ ((sr >> 6) & 1)
            sr = (sr << 1) & 0x7F
            if fb:
                sr ^= G_TAPS
    return sr

def ccsds_block(d7):
    return d7 + bytes([((~lfsr_rem(d7)) & 0x7F) << 1])   # complemented parity, filler 0

def poly_div_ok(block8):
    """Independent check: undo the complement, form the 63-bit codeword and divide by g(x)."""
    par = (~(block8[7] >> 1)) & 0x7F
    word = int.from_bytes(block8[:7], "big") << 7 | par      # 56 info bits then 7 parity
    g = 0b11000101                                            # x^7+x^6+x^2+1
    for i in range(62, 6, -1):
        if word >> i & 1:
            word ^= g << (i - 7)
    return word == 0

def cltu_ccsds(frame):
    pad = (-len(frame)) % BCH_K
    data = frame + bytes([FILL]) * pad
    blocks = [ccsds_block(data[i:i + 7]) for i in range(0, len(data), 7)]
    return START + b"".join(blocks) + TAIL, blocks, pad

cltu, blocks, pad = cltu_ccsds(frame_ad)
R["we51_fill_octets"] = pad
R["we51_codeblocks"] = len(blocks)
R["we51_cltu_octets"] = len(cltu)
R["we51_cltu_hex"] = cltu.hex(" ").upper()
R["we51_codeblocks_hex"] = [b.hex(" ").upper() for b in blocks]
R["we51_bch_polydiv_all_zero"] = all(poly_div_ok(b) for b in blocks)
up_bps = load("subsystems/ttc.yaml")["tc_uplink_rate_bps"]
R["tc_uplink_bps"] = up_bps
R["we51_cltu_time_ms"] = round(len(cltu) * 8 / up_bps * 1000, 1)
R["we51_cltu_efficiency"] = round(len(pkt) / len(cltu), 3)

# second route (c): the simulator's own CLTU encoder on the same frame
from smo_rfsim.ccsds import tc_cltu  # noqa: E402
cltu_sim = tc_cltu.encode_cltu(frame_ad)
diff_blocks = []
for i, b in enumerate(blocks):
    sb = cltu_sim[2 + 8 * i: 2 + 8 * i + 8]
    if sb != b:
        diff_blocks.append({"block": i, "ccsds": b[7], "sim": sb[7],
                            "ccsds_hex": f"0x{b[7]:02X}", "sim_hex": f"0x{sb[7]:02X}",
                            "info_equal": sb[:7] == b[:7],
                            "parity_bits_complementary": ((b[7] >> 1) ^ (sb[7] >> 1)) == 0x7F})
R["we51_sim_cltu_same_length"] = len(cltu_sim) == len(cltu)
R["we51_sim_cltu_start_tail_equal"] = cltu_sim[:2] == START and cltu_sim[-8:] == TAIL
R["we51_sim_parity_differs_blocks"] = diff_blocks
R["we51_sim_bridge_wraps_packet_not_frame"] = True   # bridge.py l.228, coordinator.py l.268
cltu_sim_pkt = tc_cltu.encode_cltu(pkt)
R["we51_sim_bridge_cltu_octets"] = len(cltu_sim_pkt)

# ---------------------------------------------------------------- WE5.2 HK channel budget
hk = load("telemetry/hk_structures.yaml")["structures"]
per_sid = []
for s in hk:
    n = sum(struct.calcsize(">" + p["pack_format"]) for p in s["parameters"])
    octets = PRI + TM_SEC + 2 + n + PEC
    per_sid.append({"sid": s["sid"], "name": s["name"], "interval_s": s["interval_s"],
                    "param_octets": n, "packet_octets": octets,
                    "bps": octets * 8 / s["interval_s"],
                    "overhead_fraction": (octets - n) / octets})
gen_bps = sum(r["bps"] for r in per_sid)
param_bps = sum(r["param_octets"] * 8 / r["interval_s"] for r in per_sid)
sim = load("simulation.yaml")

def find(d, key):
    if isinstance(d, dict):
        for k, v in d.items():
            if k == key:
                return v
            r = find(v, key)
            if r is not None:
                return r
    return None

boot = set(find(sim, "default_enabled_sids") or [])
boot_bps = sum(r["bps"] for r in per_sid if r["sid"] in boot)

FL = rfsim["ccsds"]["tm_frame_length"]                  # 1115
I_DEPTH = FL // RS_K                                     # interleave depth
assert I_DEPTH * RS_K == FL, "frame length is not a multiple of 223"
CADU = ASM + I_DEPTH * RS_N                              # 1279 octets
tiers = {t["name"]: t["bps"] for t in load("subsystems/ttc.yaml")["tm_rate_tiers"]}

def chan(bps_in, ocf=False, asm=True):
    data_field = FL - TF_TM_HDR - TF_TM_FECF - (OCF if ocf else 0)
    f = bps_in * FL / data_field * RS_N / RS_K
    return f * (CADU / (I_DEPTH * RS_N)) if asm else f

cases = {}
for label, ocf, asm in (("baseline_H1c", False, False), ("with_ASM", False, True),
                        ("with_ASM_and_OCF", True, True)):
    c = chan(gen_bps, ocf, asm)
    cases[label] = {"channel_bps": round(c, 1),
                    "duty_pct": {k: round(100 * c / v, 2) for k, v in tiers.items()},
                    "factor": round(c / gen_bps, 4)}
R["we52"] = {"gen_bps": round(gen_bps, 1), "param_bps": round(param_bps, 1),
             "header_overhead_pct": round(100 * (gen_bps - param_bps) / gen_bps, 1),
             "interleave_depth": I_DEPTH, "cadu_octets": CADU,
             "data_field_no_ocf": FL - 8, "data_field_ocf": FL - 12, "cases": cases}
# second route: frames per second x CADU bits (with OCF)
df = FL - 12
fps = gen_bps / 8 / df
R["we52"]["frame_rate_method_bps"] = round(fps * CADU * 8, 1)
R["we52"]["frame_rate_method_agrees"] = abs(fps * CADU * 8 - cases["with_ASM_and_OCF"]["channel_bps"]) < 0.1
R["we52"]["frames_per_s_ocf"] = round(fps, 4)
R["we52"]["packets_per_frame_avg"] = round(df / (gen_bps / 8 / sum(1 / r["interval_s"] for r in per_sid)), 2)

# ---------------------------------------------------------------- WE5.3 boot set at SAFE
b_noasm = chan(boot_bps, False, False)
b_asm = chan(boot_bps, False, True)
b_ocf = chan(boot_bps, True, True)
R["we53"] = {"boot_sids": sorted(boot), "boot_bps": round(boot_bps, 1),
             "safe_duty_baseline_pct": round(100 * b_noasm / tiers["SAFE"], 1),
             "safe_duty_asm_pct": round(100 * b_asm / tiers["SAFE"], 1),
             "safe_duty_asm_ocf_pct": round(100 * b_ocf / tiers["SAFE"], 1),
             "safe_frame_period_s": round(CADU * 8 / tiers["SAFE"], 3),
             "low_frame_period_s": round(CADU * 8 / tiers["LOW"], 4),
             "high_frame_period_s": round(CADU * 8 / tiers["HIGH"], 5),
             "sim_paced_packet_duty_pct": round(100 * boot_bps / tiers["SAFE"], 1),
             "packet_capacity_at_SAFE_bps": round(tiers["SAFE"] * (FL - 12) / FL * RS_K / RS_N
                                                  * (I_DEPTH * RS_N) / CADU, 1)}
# Largest SID that would still fit next to the boot set at SAFE (with ASM, no OCF)
spare = tiers["SAFE"] / (chan(1.0, False, True)) - boot_bps
R["we53"]["spare_packet_bps_at_SAFE_no_ocf"] = round(spare, 1)
R["we53"]["smallest_other_sid_bps"] = round(min(r["bps"] for r in per_sid if r["sid"] not in boot), 1)
R["we53"]["smallest_other_sid"] = min((r for r in per_sid if r["sid"] not in boot), key=lambda r: r["bps"])["sid"]

# ---------------------------------------------------------------- 5.4 FOP-1 window
mm = load("memory/memory_map.yaml")
chunk = mm["limits"]["max_load_bytes"]
mem_pkt = PRI + TC_SEC + 1 + 4 + chunk + PEC
mem_frame = TF_TC_HDR + mem_pkt + TF_TC_FECF
mem_cltu = len(START) + math.ceil(mem_frame / 7) * 8 + len(TAIL)
t_cltu = mem_cltu * 8 / up_bps
C = 299_792_458.0
RE = 6378.137e3
h = mission["orbit"]["altitude_km"] * 1e3

def slant(el_deg):
    el = math.radians(el_deg)
    return -RE * math.sin(el) + math.sqrt((RE * math.sin(el)) ** 2 + h * h + 2 * RE * h)

rt = 2 * slant(5.0) / C
fop = {}
for name, bps in tiers.items():
    t_clcw = CADU * 8 / bps          # worst case: CLCW just missed, next frame carries it
    t_loop = t_cltu + rt + t_clcw + CADU * 8 / bps   # transmit, fly, wait for frame, receive it
    fop[name] = {"clcw_period_s": round(t_clcw, 3), "loop_s": round(t_loop, 3),
                 "K_min": math.ceil(t_loop / t_cltu)}
R["fop"] = {"memload_cltu_octets": mem_cltu, "t_cltu_s": round(t_cltu, 3),
            "slant_5deg_km": round(slant(5.0) / 1e3, 1), "round_trip_ms": round(rt * 1e3, 2),
            "nadir_one_way_ms": round(h / C * 1e3, 2), "per_rung": fop,
            "farm_window_max": 254}

# ---------------------------------------------------------------- 5.6 maximum MEM_LOAD
max_pkt = TF_TC_MAX - TF_TC_HDR - TF_TC_FECF
max_data = max_pkt - PRI - TC_SEC - PEC - 1 - 4
max_cltu = len(START) + math.ceil(TF_TC_MAX / 7) * 8 + len(TAIL)
R["memload_max"] = {"max_tc_packet_octets": max_pkt, "max_memload_data_octets": max_data,
                    "eosat1_limit_octets": chunk, "max_frame_cltu_octets": max_cltu,
                    "max_frame_cltu_time_s": round(max_cltu * 8 / up_bps, 3),
                    "memload512_frame_octets": mem_frame,
                    "memload512_cltu_octets": mem_cltu,
                    "memload_max_cltu_efficiency": round(max_data / max_cltu, 3),
                    "memload512_cltu_efficiency": round(chunk / mem_cltu, 3)}

# ---------------------------------------------------------------- problem material
from smo_common.telemetry.tm_builder import TMBuilder  # noqa: E402
s11 = next(s for s in hk if s["sid"] == 11)
tb = TMBuilder(apid=mission["bootloader_apid"], time_source=lambda: 849_312_000.5)
vals = {0x0100: 29.6, 0x0101: 63.4, 0x0300: 0, 0x030A: 2, 0x0311: 0, 0x030C: 0, 0x0516: 1}
p11 = tb.build_hk_packet(11, vals, [(p["param_id"], p["pack_format"], p.get("scale", 1))
                                     for p in s11["parameters"]])
R["prob_sid11_hex"] = p11.hex(" ").upper()
R["prob_sid11_octets"] = len(p11)
from smo_rfsim.ccsds import tm_frame as tmf  # noqa: E402
R["sim_fhp_constants"] = {"FIRST_HEADER_POINTER_IDLE": hex(tmf.FIRST_HEADER_POINTER_IDLE),
                          "FIRST_HEADER_POINTER_NO_PACKET": hex(tmf.FIRST_HEADER_POINTER_NO_PACKET),
                          "ccsds_no_packet_starts": "0x7ff", "ccsds_only_idle": "0x7fe"}
R["tm_sec_hdr_octet0"] = {"tm_builder": "0x10", "ecss_packet_SecondaryHeader": f"0x{0x10 | 2:02X}",
                          "tc": "0x20"}
R["per_sid"] = per_sid
# ---------------------------------------------------------------- figures quoted in the text
f_asm = cases["with_ASM"]["factor"]; f_ocf = cases["with_ASM_and_OCF"]["factor"]
pps = sum(1 / r["interval_s"] for r in per_sid)
R["text_numbers"] = {
    "apid1_pkt_per_s_all_sids": round(pps, 4),
    "seq_wrap_h_all_sids": round(16384 / pps / 3600, 2),
    "event_118_at_safe_s_raw": round(118 * 8 / tiers["SAFE"], 3),
    "event_118_at_safe_s_channel": round(118 * 8 / tiers["SAFE"] * f_ocf, 2),
    "sim_pacing_optimism_pct": round(100 * (f_asm - 1), 1),
    "beacon_sid11_bps": round(next(r["bps"] for r in per_sid if r["sid"] == 11), 1),
    "p_cltu_any_error_ber1e-5": round(1 - (1 - 1e-5) ** (mem_cltu * 8), 4),
    "p_cltu_any_error_ber1e-6": round(1 - (1 - 1e-6) ** (mem_cltu * 8), 5),
    "p_block_ge2_ber1e-6": math.comb(64, 2) * 1e-12,
    "p_cltu_uncorrectable_ber1e-6": round(math.ceil(mem_frame / 7) * math.comb(64, 2) * 1e-12, 10),
    "efficiency_gap_pts": round(100 * (max_data / max_cltu - chunk / mem_cltu), 1),
    "farm_pairs": 256 * 256,
    "apid_plan_used": 9, "apid_remaining": 2047 - 9, "sid1_wrap_h": round(16384 / 3600, 2),
}
R["tiers"] = tiers

(HERE / "ch05_link_overheads.json").write_text(json.dumps(R, indent=2, default=str), encoding="utf-8")
for k, v in R.items():
    if k not in ("per_sid",):
        print(f"{k}: {v}")
