#!/usr/bin/env python3
"""Ch. 14 WE14.2 -- plausibility check for a GPS time step.

Inputs (sim/configs/eosat1/subsystems/obdh.yaml, manual/12_time_and_clocks.md section 7):
  nominal drift 12 ppm, unit spread 4 ppm (1 sigma), failed oscillator 500 ppm,
  jump-event threshold 1 s, AOCS SAFE_BOOT on a GPS step > 5 s.
Questions
  1. After how long a holdover does a HEALTHY clock (nominal, +3 sigma) legitimately need a
     step larger than 5 s?  t = 5 s / drift rate.
  2. Proposed plausibility bound for an accepted step after holdover t_h:
        B(t_h) = (d_nom + 3 sigma) t_h + e_0,   e_0 = 1 s (residual at last sync, the
     jump-event threshold), d in s/s.
     A step with |dt| <= B is plausible; a larger one is held until N = 3 consecutive fixes,
     1 s apart, agree to within 1 ms (persistence).
  3. With the failed oscillator (500 ppm), time to exceed 5 s and to exceed B.
Writes ch14_gps_plausibility.json.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PPM = 1e-6
D_NOM = 12.0 * PPM
SIGMA = 4.0 * PPM
D_FAIL = 500.0 * PPM
E0 = 1.0
AOCS_STEP = 5.0
DAY = 86400.0


def bound(t_h_s):
    return (D_NOM + 3 * SIGMA) * t_h_s + E0


def main():
    d3 = D_NOM + 3 * SIGMA
    out = {
        "drift_nominal_s_per_day": D_NOM * DAY,
        "drift_3sigma_s_per_day": d3 * DAY,
        "drift_failed_s_per_day": D_FAIL * DAY,
        "holdover_to_5s_nominal_days": AOCS_STEP / (D_NOM * DAY),
        "holdover_to_5s_3sigma_days": AOCS_STEP / (d3 * DAY),
        "failed_osc_to_5s_hours": AOCS_STEP / D_FAIL / 3600,
        "bound_table_s": {label: round(bound(t), 3) for label, t in
                          [("1 h", 3600), ("1 orbit 94.49 min", 94.49 * 60), ("12 h", 43200),
                           ("1 day", DAY), ("3 days", 3 * DAY), ("7 days", 7 * DAY)]},
        "failed_osc_offset_vs_bound": {
            label: {"offset_s": round(D_FAIL * t, 3), "bound_s": round(bound(t), 3),
                    "implausible": D_FAIL * t > bound(t)}
            for label, t in [("1 h", 3600), ("6 h", 6 * 3600), ("1 day", DAY)]},
        # time after which a failed oscillator's offset exceeds the bound
        "failed_osc_exceeds_bound_after_s": E0 / (D_FAIL - d3),
        "persistence": {"fixes": 3, "spacing_s": 1.0, "agreement_s": 1e-3,
                        "added_latency_s": 2.0},
    }
    (HERE / "ch14_gps_plausibility.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
