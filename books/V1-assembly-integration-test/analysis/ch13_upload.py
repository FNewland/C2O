#!/usr/bin/env python3
"""Ch. 13 -- Software-upload rehearsal sizing for EOSAT-1.

How long does it take to uplink a full application image into the upload slot
(app_b, memory/memory_map.yaml) at the 4000 bit/s TC rate (ttc.yaml), how many passes
does that span, and how many CRC checks (MEM_CHECK, S6.9, uint16 length) cover it?

Assumptions (stated in the chapter):
  [ASSUMPTION] 200 bytes of image data per MEM_LOAD packet;
  [ASSUMPTION] 80 % of each pass usable for upload (acquisition, verification, margin);
  CCSDS overheads: TC packet primary header 6 B, PUS-C TC secondary header 5 B,
  memory_id 1 B + address 4 B (tc_catalog.yaml MEM_LOAD fields), packet error control
  2 B; TC transfer frame header 5 B + FECF 2 B; CLTU = 2 B start sequence + BCH
  codeblocks of 7 information bytes in 8 bytes + 8 B tail sequence (CCSDS 231.0).
Pass durations: the 48 h SGP4 pass list of ch13_doppler.json (all five stations).
Checks: efficiency computed two ways (byte count, and per-layer product); the mean
pass length compared with the 448 s quoted in ttc.yaml.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"


def main():
    mm = yaml.safe_load((CFG / "memory" / "memory_map.yaml").read_text(encoding="utf-8"))
    ttc = yaml.safe_load((CFG / "subsystems" / "ttc.yaml").read_text(encoding="utf-8"))
    slot = next(r for r in mm["regions"] if r["name"] == "app_b")
    image_b = int(slot["size"])
    rate = float(ttc["tc_uplink_rate_bps"])
    data = 200
    pkt = data + 6 + 5 + 1 + 4 + 2
    frame = pkt + 5 + 2
    blocks = math.ceil(frame / 7)
    cltu = 2 + 8 * blocks + 8
    eff = data / cltu
    eff2 = (data / pkt) * (pkt / frame) * (frame / (7 * blocks)) * (7 * blocks / (8 * blocks)) * (8 * blocks / cltu)
    n_pkts = math.ceil(image_b / data)
    t_up = n_pkts * cltu * 8 / rate
    d = json.loads((HERE / "ch13_doppler.json").read_text(encoding="utf-8"))
    durs = [p["duration_s"] for s in d["stations"].values() for p in s["passes"]]
    mean_pass = sum(durs) / len(durs)
    usable = 0.8 * mean_pass
    n_pass = t_up / usable
    passes_per_day = len(durs) / 2.0
    # CRC checks: uint16 length field -> largest power-of-two block that fits is 32 KiB
    max_len = 2 ** 16 - 1
    blk = 2 ** int(math.floor(math.log2(max_len)))
    n_checks = math.ceil(image_b / blk)
    res = {"image_bytes": image_b, "image_kib": image_b / 1024, "tc_rate_bps": rate,
           "data_per_packet_B": data, "packet_B": pkt, "frame_B": frame, "codeblocks": blocks, "cltu_B": cltu,
           "efficiency": eff, "efficiency_check": eff2, "n_packets": n_pkts, "uplink_time_s": t_up,
           "uplink_time_min": t_up / 60, "mean_pass_s": mean_pass, "n_passes_48h_all": len(durs),
           "passes_per_day_all": passes_per_day, "usable_s_per_pass": usable, "passes_needed": n_pass,
           "passes_needed_int": math.ceil(n_pass), "mem_check_max_len_B": max_len, "crc_block_B": blk,
           "n_crc_checks": n_checks, "ttc_yaml_quoted_mean_pass_s": 448.0}
    # problem variant: 400 B of data per packet
    v = {}
    for dv in (400,):
        pk = dv + 18; fr = pk + 7; bl = math.ceil(fr / 7); cl = 2 + 8 * bl + 8
        tv = math.ceil(image_b / dv) * cl * 8 / rate
        v[str(dv)] = {"cltu_B": cl, "efficiency": dv / cl, "uplink_time_s": tv, "passes_needed": tv / usable}
    res["variants"] = v
    (HERE / "ch13_upload.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for k, v in res.items():
        print(f"{k:28s} {v:.4g}" if isinstance(v, float) else f"{k:28s} {v}")


if __name__ == "__main__":
    main()
