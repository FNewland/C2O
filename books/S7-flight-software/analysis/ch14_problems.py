#!/usr/bin/env python3
"""Ch. 14 problem answers. Writes ch14_problems.json.

P14.2 S11 schedule with static storage: 256 entries (mcs/pus_services.yaml s11 max_commands),
      each a 6-octet CUC release time plus a TC packet of at most 1024 - 5 - 2 = 1017 octets
      (TC frame maximum minus header and FECF): bytes to reserve.
P14.3 N-version (3 versions, majority): per-input failure probability p = 1e-3 each.
      Independent: 3p^2 - 2p^3. Correlated: P(second fails | first fails) = 0.1 and
      P(third fails | two fail) = 0.5 -> P(>= 2 fail) by the chain rule.
P14.4 Conversion to a 16-bit signed integer: value 40 000 units; the largest scale factor
      2^-k that fits; the resolution lost; saturation value.
P14.7 Attitude-error field (H, unsigned 16-bit): scale that keeps 0..180 deg with the finest
      resolution; resolution at scale 100 and at that scale.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    entry = 6 + (1024 - 5 - 2)
    p = 1e-3
    indep = 3 * p**2 - 2 * p**3
    q2, q3 = 0.1, 0.5
    # P(exactly two) + P(three) with exchangeable correlation:
    p_two_or_more = 3 * p * q2 * (1 - q3) + p * q2 * q3
    k = 0
    while 40000 / 2**k > 32767:
        k += 1
    best_scale = math.floor(65535 / 180)
    out = {
        "P14_2": {"entry_octets": entry, "entries": 256, "bytes": 256 * entry,
                  "kib": 256 * entry / 1024},
        "P14_3": {"independent": indep, "correlated": p_two_or_more,
                  "ratio": p_two_or_more / indep},
        "P14_4": {"shift_k": k, "scaled_value": 40000 / 2**k, "resolution_units": 2**k,
                  "saturated_value": 32767},
        "P14_7": {"best_integer_scale": best_scale, "resolution_deg_at_best": 1 / best_scale,
                  "resolution_deg_at_100": 0.01, "max_deg_at_best": 65535 / best_scale},
    }
    (HERE / "ch14_problems.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
