#!/usr/bin/env python3
"""S8 Chapter 8: numerical answers to the end-of-chapter problems (writes ch08_problems.json)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch08_polarisation_loss as pl  # noqa: E402

C = 299_792_458.0
d8 = json.load(open(HERE.parent / "ch08_directivity.json"))
a = {}
# P8.1 cos^2 forward-hemisphere pattern: D = 2(q+1) = 6; with radiation efficiency 0.85
a["p1_D"] = 2 * (2 + 1)
a["p1_D_dbi"] = 10 * math.log10(a["p1_D"])
a["p1_G_dbi"] = 10 * math.log10(0.85 * a["p1_D"])
# P8.2 aperture of a 6.5 dBi patch at 2.2 GHz (use exact 6.5 dBi)
lam = C / 2.2e9
a["p2_Ae_cm2"] = 1e4 * lam ** 2 * 10 ** 0.65 / (4 * math.pi)
# P8.3 VSWR 2
g = 1 / 3
a["p3_rl_db"] = -20 * math.log10(g)
a["p3_ml_db"] = -10 * math.log10(1 - g * g)
# P8.4 AR 3 dB spacecraft, AR 1 dB ground: worst and best
a["p4_worst_db"] = pl.loss_db(pl.plf_closed(pl.ar_lin(3), pl.ar_lin(1), True, math.pi / 2))
a["p4_best_db"] = pl.loss_db(pl.plf_closed(pl.ar_lin(3), pl.ar_lin(1), True, 0.0))
# P8.5 far field of a 0.3 m X-band array at 8.4 GHz
lx = C / 8.4e9
a["p5_fraunhofer_m"] = 2 * 0.3 ** 2 / lx
a["p5_ten_lambda_m"] = 10 * lx
a["p5_ten_D_m"] = 3.0
a["p5_practical_m"] = max(a["p5_fraunhofer_m"], a["p5_ten_lambda_m"], a["p5_ten_D_m"])
# P8.6 Kraus for 60 x 60 deg and the cos^q value with the same HPBW
a["p6_kraus_dbi"] = 10 * math.log10(41253 / 3600)
q = math.log(0.5) / math.log(math.cos(math.radians(30)))
a["p6_q"] = q
a["p6_cosq_dbi"] = 10 * math.log10(2 * (q + 1))
# P8.7 Faraday at 437.5 MHz through a pass: thin-shell obliquity at 5 deg, shell 350 km
R, hi = 6371.0, 350.0
obl = 1 / math.sqrt(1 - (R * math.cos(math.radians(5)) / (R + hi)) ** 2)
a["p7_obliquity_5deg"] = obl
a["p7_rotation_zenith_deg"] = 2.36e4 * 5e-5 * 10e16 / 437.5e6 ** 2 * 180 / math.pi
a["p7_rotation_5deg_deg"] = a["p7_rotation_zenith_deg"] * obl
# P8.8 dipole efficiency with 2 ohm loss resistance
a["p8_eff"] = d8["Rr_half_ohm"] / (d8["Rr_half_ohm"] + 2.0)
a["p8_loss_db"] = -10 * math.log10(a["p8_eff"])
json.dump(a, open(HERE.with_suffix(".json"), "w"), indent=1)
for k, v in a.items():
    print(f"{k:26s} {v:.4f}")
