#!/usr/bin/env python3
"""Ch. 16 problem answers. Writes ch16_problems.json.

P16.2 Anti-replay window W: the receiver accepts a sequence number n with
      stored < n <= stored + W. (a) longest run of lost frames tolerated: W - 1 frames lost
      and the next still accepted means W frames since the last accepted, so a run of
      W - 1 losses is tolerated; (b) with independent frame loss p = 0.01, probability of a
      run of W consecutive losses (which desynchronises) for W = 4, 8, 16.
P16.5 200 short telecommands per day (CLTU 34 octets plain, 58 with the 22-octet SDLS
      profile, ch16_sdls_overhead) at 4000 bit/s: added uplink time per day; fraction of
      one 570 s pass.
P16.7 Sequence-number field of 2 octets at 10 000 frames per day: days to roll over.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    d = json.loads((HERE / "ch16_sdls_overhead.json").read_text())
    plain, sdls = d["profiles"]["auth_cmac"]["short_tc_plain_vs_sdls_cltu"]
    added = 200 * (sdls - plain) * 8 / 4000
    out = {
        "P16_2": {"tolerated_losses": "W - 1",
                  "p_run_of_W_losses": {str(w): 0.01**w for w in (4, 8, 16)}},
        "P16_5": {"plain_cltu": plain, "sdls_cltu": sdls,
                  "added_s_per_day": added, "share_of_570s_pass_pct": 100 * added / 570},
        "P16_7": {"days_to_rollover_2_octets": 2**16 / 10000},
    }
    (HERE / "ch16_problems.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
