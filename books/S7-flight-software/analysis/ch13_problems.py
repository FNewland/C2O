#!/usr/bin/env python3
"""Ch. 13 problem answers. Writes ch13_problems.json.

P13.1 CCSDS TM pseudo-randomiser period (255 bits, h(x) = x^8+x^7+x^5+x^3+1) over one
      1115-octet frame: number of periods; generated here by an LFSR to confirm the period.
P13.2 VC frame count (8 bits): frames on one VC before wrap; BMC depth to see the wrap.
P13.3 Tests for a 95 % chance of exercising an FSM transition hit with probability 1e-3
      per test: n = ln(0.05)/ln(1 - 1e-3).
P13.4 16-bit counter, 3 years, estimate rate (E-6 basis): simplex and TMR (no refresh)
      failure probabilities; area.
P13.5 Expected user-logic upsets over the mission for 2000 flops (ch13_tmr_reliability).
P13.6 SRAM FPGA: 20 Mbit configuration, 10 % essential bits, same per-bit rate; essential
      upsets per day; mean fraction of time with a functional error for scrub periods 10 s,
      60 s, 600 s (unavailability ~ lambda_e * T_s / 2); scrub period for 1e-6 unavailability.
P13.7 k-induction depth and counter width for a 10 s watchdog at a 1 kHz tick.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAM_DAY = 1.0 / (256 * 2**20 * 8)


def lfsr_period():
    # Fibonacci LFSR for x^8 + x^7 + x^5 + x^3 + 1, all-ones seed (CCSDS 131.0-B-5)
    s = 0xFF
    start = s
    for n in range(1, 1000):
        bit = ((s >> 7) ^ (s >> 6) ^ (s >> 4) ^ (s >> 2)) & 1
        s = ((s << 1) | bit) & 0xFF
        if s == start:
            return n
    return None


def main():
    per = lfsr_period()
    t3y = 3 * 365.25
    r = math.exp(-LAM_DAY * t3y)
    out = {
        "P13_1": {"period_bits": per, "frame_bits": 1115 * 8, "periods_per_frame": 1115 * 8 / per},
        "P13_2": {"frames_before_wrap": 256, "bmc_depth_frames": 257},
        "P13_3": {"tests_95pct": math.ceil(math.log(0.05) / math.log(1 - 1e-3))},
        "P13_4": {"p_simplex": 1 - r**16, "p_tmr_no_refresh": 1 - (3 * r**2 - 2 * r**3)**16,
                  "flops_tmr": 48, "voters": 16},
        "P13_5": {"expected_upsets": 2000 * LAM_DAY * t3y},
    }
    lam_e_day = 20e6 * 0.10 * LAM_DAY
    lam_e_s = lam_e_day / 86400
    out["P13_6"] = {"essential_upsets_per_day": lam_e_day,
                    "unavailability": {str(ts): lam_e_s * ts / 2 for ts in (10, 60, 600)},
                    "scrub_period_for_1e-6_s": 2e-6 / lam_e_s}
    T = 10 * 1000
    out["P13_7"] = {"T_ticks": T, "counter_bits": math.ceil(math.log2(T + 1)),
                    "plain_k": T + 1, "with_invariant_k": 1}
    (HERE / "ch13_problems.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
