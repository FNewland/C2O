#!/usr/bin/env python3
"""S1 Ch. 13 -- problem answers and small in-text numbers (sine-burst window). Runs ch13_test_levels.py first."""
import json, math, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; OUT = HERE / "out"; G0 = 9.80665
subprocess.run([sys.executable, str(HERE / "ch13_test_levels.py")], check=True, capture_output=True)
T = json.loads((OUT / "ch13_test_levels.json").read_text())
r = {}
r["P1"] = {"pf_grms": math.sqrt(0.04 * 1980), "acc_grms": math.sqrt(0.02 * 1980)}
r["P2"] = {"f_up": 20 * 0.025 / 0.01, "f_down": 500 * 0.04 / 0.025}
ts = math.log2(2000 / 10) / 4
r["P3"] = {"t_survey": ts, "t_axis": 2 * ts + 1, "t_total": 3 * (2 * ts + 1) + ts}
r["P4"] = {"shift_pct": 100 * (372 - 391.6) / 391.6, "k_loss_pct": 100 * (1 - (372 / 391.6) ** 2)}
a = 15.0; fmax = 150 * math.sqrt(1 - 1 / 1.05)
r["P5"] = {"a_g": a, "fmax": fmax, "d_mm": 1e3 * a * G0 / (2 * math.pi * fmax) ** 2}
# P9: Y axis Q=25, notch the two largest only
y = T["primary_mode"]["y_Q25"]; big = sorted(y["rows"], key=lambda q: -q["F3_N"])[:2]
others = math.sqrt(y["F_residual_N"] ** 2 + sum(q["F3_N"] ** 2 for q in y["rows"] if q not in big))
allow = math.sqrt(max(y["F_QS_test_N"] ** 2 - others ** 2, 0))
cur = math.sqrt(sum(q["F3_N"] ** 2 for q in big))
r["P9"] = {"others_N": others, "allow_N": allow, "current_N": cur, "depth_dB": 20 * math.log10(allow / cur)}
# in-text: stroke-limited lower burst frequency for 25 mm p-p stroke (Ch. 2 assumption)
d = 0.0125
r["burst_fmin"] = {"axial_Hz": math.sqrt(12.5 * G0 / d) / (2 * math.pi), "lateral_Hz": math.sqrt(21.25 * G0 / d) / (2 * math.pi),
                   "d_lat_25Hz_mm": 1e3 * 21.25 * G0 / (2 * math.pi * 25) ** 2, "d_ax_10Hz_mm": 1e3 * 12.5 * G0 / (2 * math.pi * 10) ** 2}
r["notch_force_factor"] = 10 ** (T["notch_y"]["depth_dB"] / 20)
fb = 384.7   # Ch. 8 frequency allocation (S1-X8-02) for the imager bracket
r["imager_at_allocation"] = {"f_Hz": fb, "grms": math.sqrt(math.pi / 2 * fb * 10 * 0.04), "g3": 3 * math.sqrt(math.pi / 2 * fb * 10 * 0.04), "F3_N": 3 * math.sqrt(math.pi / 2 * fb * 10 * 0.04) * G0 * 1.10}
r["sqrt085_shift_pct"] = 100 * (1 - math.sqrt(0.85))
OUT.joinpath("ch13_problems.json").write_text(json.dumps(r, indent=2))
print(json.dumps(r, indent=1))
