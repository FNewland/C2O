#!/usr/bin/env python3
"""Ch. 16 WE16.2 -- cost of SDLS telecommand authentication on EOSAT-1 (extension E-8).

Field lengths fixed in Ch. 16 (CCSDS 355.0-B-2 table 6-1 ranges in brackets):
  Security Header: SPI 2 octets (fixed 16 bits), IV 0 (0-32), Sequence Number 4 (2-8),
  Pad Length 0 (0-2); Security Trailer: MAC 16 (8-64). Total 22 octets per TC frame.
  Alternative AEAD profile for comparison: IV 12 serving as sequence number, SN 0, MAC 16:
  30 octets.
Frame and CLTU arithmetic as H4b (CCSDS 232.0-B-4 5-octet header, 2-octet FECF, 1024-octet
maximum; CCSDS 231.0-B-4: start 2, codeblocks of 8 carrying 7, tail 8).
Cases
  * MEM_LOAD of 512 octets (H4a-H4c): CLTU length, frame length, full-image uplink time at
    4000 bit/s, change against H4c;
  * a short command (TC[17,1], no application data) and a typical S8 function with 2
    octets of arguments;
  * MAC forgery: probability per attempt 2^-(8 * MAC octets); attempts possible in one
    570 s pass (longest pass, Ch. 11) at 4000 bit/s with short CLTUs;
  * sequence-number lifetime at 10 000 authenticated frames per day for a 4-octet field.
Writes ch16_sdls_overhead.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
TC_HDR, FECF, FRAME_MAX = 5, 2, 1024
CLTU_START, CB, CB_INFO, CLTU_TAIL = 2, 8, 7, 8
PKT_PRI, TC_SEC, PEC = 6, 3, 2
RATE = 4000.0
IMAGE = 524288
LOAD = 512
MAX_PASS_S = 570.0   # longest pass from the propagator (O1 NUMBER_LOG 9.5 min; Ch. 11)
PROFILES = {"auth_cmac": {"spi": 2, "iv": 0, "sn": 4, "pl": 0, "mac": 16},
            "aead_gcm": {"spi": 2, "iv": 12, "sn": 0, "pl": 0, "mac": 16}}


def tc_packet(app_data):
    return PKT_PRI + TC_SEC + app_data + PEC


def frame_len(pkt, sec=0):
    return TC_HDR + sec + pkt + FECF


def cltu_len(frame):
    return CLTU_START + math.ceil(frame / CB_INFO) * CB + CLTU_TAIL


def case(app_data, sec):
    p = tc_packet(app_data)
    f = frame_len(p, sec)
    c = cltu_len(f)
    return {"app_data": app_data, "packet": p, "frame": f, "frame_ok": f <= FRAME_MAX,
            "cltu": c, "airtime_s": c * 8 / RATE}


def main():
    out = {"profiles": {}}
    base_load = case(1 + 4 + LOAD, 0)
    n_loads = IMAGE // LOAD
    base_time = n_loads * base_load["cltu"] * 8 / RATE
    for name, pr in PROFILES.items():
        sec = sum(pr.values())
        load = case(1 + 4 + LOAD, sec)
        t = n_loads * load["cltu"] * 8 / RATE
        short = [case(0, 0), case(0, sec)]
        s8 = [case(1 + 2, 0), case(1 + 2, sec)]   # S8: function id u8 + 2 octets args
        mac_bits = 8 * pr["mac"]
        attempts = MAX_PASS_S / short[1]["airtime_s"]
        out["profiles"][name] = {
            "fields": pr, "security_octets": sec,
            "mem_load": load,
            "image_upload_s": t, "image_upload_increase_pct": 100 * (t / base_time - 1),
            "image_upload_passes_570s": t / MAX_PASS_S,
            "short_tc_plain_vs_sdls_cltu": [short[0]["cltu"], short[1]["cltu"]],
            "short_tc_increase_pct": 100 * (short[1]["cltu"] / short[0]["cltu"] - 1),
            "s8_tc_plain_vs_sdls_cltu": [s8[0]["cltu"], s8[1]["cltu"]],
            "s8_tc_increase_pct": 100 * (s8[1]["cltu"] / s8[0]["cltu"] - 1),
            "max_load_bytes_in_one_frame": FRAME_MAX - TC_HDR - sec - FECF - PKT_PRI - TC_SEC - PEC - 5,
            "forgery_p_per_attempt_log10": -mac_bits * math.log10(2),
            "attempts_per_pass": attempts,
            "forgery_p_per_pass_log10": math.log10(attempts) - mac_bits * math.log10(2),
        }
    out["baseline_mem_load"] = base_load
    out["max_load_bytes_in_one_frame_plain"] = FRAME_MAX - TC_HDR - FECF - PKT_PRI - TC_SEC - PEC - 5
    out["baseline_image_upload_s"] = base_time
    sn_bits = 8 * PROFILES["auth_cmac"]["sn"]
    out["sequence_number_lifetime_years_at_10000_per_day"] = 2**sn_bits / 10000 / 365.25
    out["truncated_mac_8_octets_forgery_p_log10"] = -64 * math.log10(2)
    (HERE / "ch16_sdls_overhead.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
