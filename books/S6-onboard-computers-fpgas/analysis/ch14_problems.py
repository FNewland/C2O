#!/usr/bin/env python3
"""S6 Ch 14 -- answers to the end-of-chapter problems (writes results_ch14_problems.json)."""
import json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
lv = json.loads((HERE / "results_ch14_levels.json").read_text())
lo, hi = lv["obc_ranges_C"]["protoflight"]
span = hi - lo
cyc_h = 2 * span / 60 + 2 * (2 + 3)
A = {"14.2_span_K": span, "14.2_cycle_h": cyc_h, "14.2_four_cycles_h": 4 * cyc_h,
     "14.3_sigma_UL": -math.log(0.05) / 1e7, "14.3_fluence": -math.log(0.05) / 1e-8,
     "14.6_n": math.ceil(math.log(0.10) / math.log(0.999)),
     "bringup_current_A_at_24V": json.loads((HERE / "results_ch13_derating.json").read_text())["optB_board_input_W"] / 24}
(HERE / "results_ch14_problems.json").write_text(json.dumps(A, indent=1))
print(json.dumps(A, indent=1))
