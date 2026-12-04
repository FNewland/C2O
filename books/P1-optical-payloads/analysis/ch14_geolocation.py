#!/usr/bin/env python3
"""P1 Ch. 14 -- geolocation residual budget after commissioning (Worked example 14.3)
and the first-light pointing gate.

  G1  Ground displacement of the 0.05 deg (3 sigma) FINE_POINT capture gate and of
      an assumed 0.10 deg launch misalignment, small angle vs exact tangent.
  G2  Static boresight bias estimated from N commissioning images with ground
      control points: per-image error = RSS(pointing 0.007 deg 1 sigma, GCP
      matching 0.3 px, orbit 10 m [ASSUMPTION]); bias uncertainty / sqrt(N).
      Monte Carlo check of the 1/sqrt(N) law.
  G3  Residual geolocation budget (1 sigma, per axis) after calibration:
      pointing (H6), orbit knowledge, timing, thermo-elastic line of sight
      (Ch. 12, 0.25 IFOV), residual bias (G2); RSS in metres and GSD.
Writes ch14_geolocation.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim/configs/eosat1"
orb = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))
aocs = yaml.safe_load(open(CFG / "subsystems/aocs.yaml", encoding="utf-8"))
pay = yaml.safe_load(open(CFG / "subsystems/payload.yaml", encoding="utf-8"))
H = float(orb["altitude_km"]) * 1e3
SIG_FP = float(aocs["control"]["modes"]["FINE_POINT"]["pointing_sigma_deg"])
IFOV = pay["pixel_pitch_um"] * 1e-6 / (pay["focal_length_mm"] * 1e-3)
GSD = H * IFOV
RNG = np.random.default_rng(14)

def ground(deg):
    return H * math.tan(math.radians(deg)), H * math.radians(deg)

g1 = {}
for lab, a in (("capture gate 0.05 deg (3 sigma)", 0.05), ("launch misalignment 0.10 deg [ASSUMPTION]", 0.10),
               ("FINE_POINT 1 sigma", SIG_FP), ("manual 06 imaging constraint 0.5 deg", 0.5)):
    ex, sm = ground(a)
    g1[lab] = {"m_exact": round(ex, 1), "m_small_angle": round(sm, 1), "GSD": round(ex / GSD, 2)}

V_G = 7042.3                       # m/s sub-satellite speed (H2)
SIG_ORBIT = 10.0                   # m per axis [ASSUMPTION: GPS-based orbit knowledge]
SIG_TIME = 1e-3                    # s [ASSUMPTION: GPS-disciplined time-tag residual]
SIG_GCP = 0.3 * GSD                # GCP chip matching 0.3 px [ASSUMPTION]
sig_point = ground(SIG_FP)[0]
per_image = math.sqrt(sig_point ** 2 + SIG_GCP ** 2 + SIG_ORBIT ** 2)
g2 = {"per_image_m": round(per_image, 1)}
for n in (5, 10, 20, 40):
    sims = RNG.normal(0, per_image, (5000, n)).mean(axis=1)
    g2[f"N{n}"] = {"bias_sigma_m": round(per_image / math.sqrt(n), 1), "mc_m": round(float(sims.std()), 1)}
N_CAL = 20
items = {"pointing (FINE_POINT, H6)": sig_point, "orbit knowledge": SIG_ORBIT,
         "time tagging (1 ms x ground speed)": SIG_TIME * V_G,
         "thermo-elastic line of sight (0.25 IFOV, Ch. 12)": 0.25 * IFOV * H,
         f"residual bias after {N_CAL} GCP images": per_image / math.sqrt(N_CAL)}
rss = math.sqrt(sum(v * v for v in items.values()))
g3 = {k: round(v, 1) for k, v in items.items()}
g3["RSS_m"] = round(rss, 1); g3["RSS_GSD"] = round(rss / GSD, 2)
g3["pointing_share_of_variance"] = round(sig_point ** 2 / rss ** 2, 3)
g3["requirement_half_300m_cell_m"] = 150.0
g3["meets_150m_at_2sigma"] = 2 * rss <= 150.0
out = {"GSD_m": round(GSD, 2), "G1": g1, "G2": g2, "G3": g3}
with open(HERE / "ch14_geolocation.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
