#!/usr/bin/env python3
"""S6 Ch 12 -- answers to the end-of-chapter problems, from results_ch12.json where they depend on
the flow's outputs. Writes analysis/results_ch12_problems.json."""
import binascii, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
r = json.loads((HERE / "results_ch12.json").read_text())
A = {}
A["12.1_crc_check"] = f"0x{binascii.crc_hqx(b'123456789', 0xFFFF):04X}"
A["12.2_p_caught"] = (1 / 80e6) / (1 / 12e6)
n = 30 * 50e6
A["12.3_cycles"] = n; A["12.3_bits"] = math.ceil(math.log2(n)); A["12.3_ff"] = A["12.3_bits"] + 2
f = r["synth"]["scrub_top"]["fmax_mhz"]
A["12.4a_slack_ns"] = 1e3 / 12 - 1e3 / f
A["12.4b_shrink_ns"] = 1e3 / f - 1e3 / 40
A["12.6_icarus_s"] = r["speed"]["icarus_s"] * 200
A["12.6_verilator_s"] = r["speed"]["verilator_run_s"] * 200
A["12.7_n"] = math.ceil(math.log(0.05) / math.log(0.99))
lc = {k: v["logic_cells"] for k, v in r["synth"].items()}
A["12.8_fraction"] = {k: v / 5280 for k, v in lc.items()}
A["12.8_total_lc"] = sum(lc.values()); A["12.8_total_frac"] = A["12.8_total_lc"] / 5280
fm = r["synth"]["tmr_keep_top"]["fmax_mhz"]
A["12.9_fmax_mhz"] = 1e3 / (1e3 / fm + 4.0)
(HERE / "results_ch12_problems.json").write_text(json.dumps(A, indent=1))
print(json.dumps(A, indent=1))
