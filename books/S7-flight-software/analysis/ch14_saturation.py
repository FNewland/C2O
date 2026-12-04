#!/usr/bin/env python3
"""Ch. 14 WE14.1 -- range analysis of HK packing and the non-finite-value case.

1. Reads telemetry/hk_structures.yaml and, for every integer field, computes the
   engineering range the field can carry: [lo/scale, hi/scale] with lo, hi of the pack
   format (B, b, H, h, I, i). Counts fields by format.
2. Works the attitude-error field 0x0217 (SID 2): range at the present scale (100) and at
   the historical scale (1000) recorded in the tm_builder comment.
3. Test vectors through the simulator's own packer (smo_common TMBuilder.build_hk_packet):
   121, 180, 655.35, 700, 1e9, -1, NaN, +inf, -inf; decodes the packed field.
Writes ch14_saturation.json.
"""
from __future__ import annotations

import json
import math
import struct
import sys
from collections import Counter
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim/configs/eosat1"
sys.path.insert(0, str(REPO / "sim/packages/smo-common/src"))
from smo_common.telemetry.tm_builder import TMBuilder  # noqa: E402

RANGES = {"B": (0, 255), "b": (-128, 127), "H": (0, 65535), "h": (-32768, 32767),
          "I": (0, 2**32 - 1), "i": (-2**31, 2**31 - 1)}


def main():
    hk = yaml.safe_load((CFG / "telemetry/hk_structures.yaml").read_text(encoding="utf-8"))
    structs = hk.get("structures", hk) if isinstance(hk, dict) else hk
    fields = []
    for st in structs:
        sid = st.get("sid")
        for p in st.get("parameters", []):
            fields.append((sid, int(p["param_id"]), p["pack_format"], float(p.get("scale", 1))))
    fmt_count = Counter(f[2] for f in fields)
    int_fields = [f for f in fields if f[2] in RANGES]
    att = [f for f in fields if f[1] == 0x0217]
    rng = {}
    for sid, pid, fmt, scale in att:
        lo, hi = RANGES[fmt]
        rng = {"sid": sid, "format": fmt, "scale": scale,
               "range_deg": [lo / scale, hi / scale],
               "resolution_deg": 1 / scale,
               "range_at_historical_scale_1000_deg": [lo / 1000, hi / 1000]}
    b = TMBuilder(1, time_source=lambda: 0.0)
    vectors = [121.0, 180.0, 655.35, 700.0, 1e9, -1.0, math.nan, math.inf, -math.inf]
    results = []
    for v in vectors:
        pkt = b.build_hk_packet(2, {0x0217: v}, [(0x0217, "H", 100)])
        raw = struct.unpack(">H", pkt[17:19])[0]       # 6 primary + 9 secondary + 2 SID
        results.append({"input_deg": repr(v), "packed_raw": raw, "decoded_deg": raw / 100})
    out = {"n_structures": len(structs), "n_fields": len(fields),
           "n_integer_fields": len(int_fields), "fields_by_format": dict(fmt_count),
           "att_error_0x0217": rng, "vectors": results}
    (HERE / "ch14_saturation.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
