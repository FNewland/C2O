#!/usr/bin/env python3
"""P2 Chapter 1 -- resource envelope of a hosted RF payload on EOSAT-1.

Reads the EOSAT-1 configuration (sim/configs/eosat1/) and the O1 number log,
adds the EOSAT-1/AIS extensions (E1-E7, EOSAT1_EXTENSIONS.md) and prints the
numbers used in Chapter 1 (WE1.1, Section 1.3, problems). Each block carries
an independent check.

Run:  python3 analysis/ch01_resource_envelope.py [--json]
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
NUMBER_LOG = REPO / "books" / "O1-spacecraft-mission-operations" / "NUMBER_LOG.md"
C = 299_792_458.0


def y(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def log_row(label):
    for line in NUMBER_LOG.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) > 3 and cells[1].startswith(label):
            return cells[2], cells[-2] if len(cells) > 6 else ""
    raise KeyError(label)


def power_row(label):
    val, note = log_row(label)
    gen, load, margin = (float(v) for v in re.findall(r"[-+]?\d+\.\d+", val)[:3])
    return gen, load, margin


eps = y("subsystems/eps.yaml")
payload = y("subsystems/payload.yaml")
prop = y("subsystems/prop.yaml")
geom = y("geometry.yaml")
ttc = y("subsystems/ttc.yaml")
sim = y("simulation.yaml")

P_AIS = 3.5                 # W, E1 (estimated)
M_AIS = 0.30                # kg, E6 (estimated)
MSG_B, MSG_DAY = 48, 1.0e6  # E5, [ASSUMPTION A4]
F_AIS = 161.975e6
N_REV = float(y("orbit.yaml")["tle_line2"][52:63])
R = {}

# ---- power: four reference profiles from the O1 log, AIS continuous on top
for prof in ("nominal — worst-beta", "nominal — max-eclipse",
             "nominal_imaging — worst-beta", "nominal_imaging — max-eclipse",
             "quiescent — worst-beta"):
    g, l, m = power_row(prof)
    key = prof.replace(" — ", "_").replace("-", "_")
    R[f"pwr_{key}"] = {
        "gen_w": g, "load_w": l, "margin_w": m, "ratio": g / l,
        "margin_with_ais_w": m - P_AIS, "ratio_with_ais": g / (l + P_AIS),
        # check: margin from gen-load directly
        "check_margin_from_gen_load_w": g - (l + P_AIS),
    }
# imaging increment already flown in the power analysis
g, l_nom, _ = power_row("nominal — worst-beta")
_, l_img, _ = power_row("nominal_imaging — worst-beta")
R["imaging_increment_w"] = l_img - l_nom
R["ais_energy_per_orbit_wh"] = P_AIS * 86400.0 / N_REV / 3600.0
R["orbit_period_min"] = 1440.0 / N_REV
# break-even: how much continuous payload power the nominal worst-beta case could take at ratio 1.10
R["max_added_load_at_ratio_1p10_w"] = g / 1.10 - l_nom

# ---- load-shed placement
R["load_shed_order_config"] = sim["eps"]["load_shed"]["order"]
R["load_shed_levels_v"] = sim["eps"]["load_shed"]["levels_v"]

# ---- payload power lines compared
R["imager_power_w"] = eps["payload_power_w"]
R["imager_standby_w"] = eps["payload_standby_power_w"]
R["ais_over_imager"] = P_AIS / eps["payload_power_w"]
# bottom-up check of E1: two LNAs at 5 V x 56 mA (MC-PSA4)
R["lna_pair_w"] = 2 * 5.0 * 0.056
R["rfic_fpga_allowance_w"] = P_AIS - R["lna_pair_w"]

# ---- storage (E4)
seg_mb = payload["total_storage_mb"] / payload["num_memory_segments"]
ais_mb_day = MSG_B * MSG_DAY / 1e6
R["segment_mb"] = seg_mb
R["ais_mb_day"] = ais_mb_day
R["segment_days_of_ais"] = seg_mb / ais_mb_day
R["images_per_segment"] = seg_mb / payload["image_size_mb"]
R["ais_mb_per_orbit"] = ais_mb_day / N_REV
R["check_segment_days_from_orbits"] = seg_mb / R["ais_mb_per_orbit"] / N_REV

# ---- mass (E6) against baseline
dry = float(prop["sc_dry_mass_kg"])
R["dry_kg"] = dry
R["variant_dry_kg"] = dry + M_AIS
R["wet_kg"] = dry + float(prop["propellant_mass_kg"])   # 12.378 kg, iodine baseline 2026-12-04 (was 12.40)
R["variant_wet_kg"] = R["wet_kg"] + M_AIS
R["cds_6u_kg"] = 12.00
R["variant_over_cds_kg"] = R["variant_wet_kg"] - 12.00
R["unmodelled_mass_kg"] = 12.0 - 10.90   # tcs node sum with the 0.82 kg iodine unit (11.23 kg with the former module)
R["iodine_saving_kg"] = 1.15 - 0.82       # held as unallocated margin by prop.yaml (EOSAT1_IODINE_BASELINE §3.3)
R["ais_mass_fraction_of_dry"] = M_AIS / dry

# ---- faces and antenna real estate
X, Yd, Z = geom["bus"]["size_m"]
faces = {"+-X": Yd * Z, "+-Y": X * Z, "+-Z": X * Yd}
R["face_areas_m2"] = faces
lam = {f: C / f for f in (F_AIS, 437.5e6, 1090e6, 1575.42e6, 2200e6, 9.65e9)}
R["wavelength_m"] = {f"{f/1e6:.3f}MHz": l for f, l in lam.items()}
R["quarter_wave_m"] = {f"{f/1e6:.3f}MHz": l / 4 for f, l in lam.items()}
R["bus_longest_dim_over_lambda_ais"] = Z / lam[F_AIS]
R["bus_diagonal_m"] = math.sqrt(X ** 2 + Yd ** 2 + Z ** 2)
R["bus_diagonal_over_lambda_ais"] = R["bus_diagonal_m"] / lam[F_AIS]
# max directivity of an aperture the size of the +Z face (2 x 2 patch problem) at 1575 MHz
A_z = faces["+-Z"]
R["aperture_limit_dbi_pz_1575"] = 10 * math.log10(4 * math.pi * A_z / lam[1575.42e6] ** 2)
R["aperture_limit_dbi_px_1575"] = 10 * math.log10(4 * math.pi * faces["+-X"] / lam[1575.42e6] ** 2)

# ---- data: daily volume vs downlink (re-use of H5 values for the chapter)
passes, _ = log_row("Passes per day, all stations")
pass_min, _ = log_row("Pass duration, mean")
tiers = {t["name"]: t["bps"] for t in ttc["tm_rate_tiers"]}
cap_low = float(passes) * float(pass_min) * 60 * tiers["LOW"] / 8 / 1e6
cap_high = float(passes) * float(pass_min) * 60 * tiers["HIGH"] / 8 / 1e6
R["cap_low_mb_day"] = cap_low
R["cap_high_mb_day"] = cap_high
R["ais_share_low"] = ais_mb_day / cap_low
R["ais_share_high"] = ais_mb_day / cap_high
# images per day the HIGH capacity holds, for comparison
R["images_per_day_high_capacity"] = cap_high / payload["image_size_mb"]
R["ais_day_in_image_equivalents"] = ais_mb_day / payload["image_size_mb"]

# ---- latency (problem): mean wait to next contact for a random detection
R["contact_duty_from_log"] = float(passes) * float(pass_min) / 1440.0

# ---- problem 1.5: daily rate that fills one segment in 7 days
R["p15_mb_day_for_7_days"] = seg_mb / 7.0
R["p15_msgs_day"] = seg_mb / 7.0 * 1e6 / MSG_B
R["p15_share_high"] = seg_mb / 7.0 / cap_high
# ---- problem 1.8: equal-spacing estimate of contact gap
cyc = 1440.0 / float(passes)
R["p18_cycle_min"] = cyc
R["p18_gap_min"] = cyc - float(pass_min)
R["p18_mean_wait_min"] = (cyc - float(pass_min)) / 2
R["p18_median_gap_log_min"] = float(log_row("Gap between contacts, median")[0])
R["one_lna_w"] = 5.0 * 0.056
# ---- problem 1.1 extras
R["p11_imaging_plus_ais_load_w"] = l_img_me = power_row("nominal_imaging — max-eclipse")[1] + P_AIS

if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps(R, indent=2, default=str))
    else:
        for k, v in R.items():
            if isinstance(v, dict):
                print(f"== {k}")
                for kk, vv in v.items():
                    print(f"   {kk:34s} {vv:.4g}" if isinstance(vv, float) else f"   {kk:34s} {vv}")
            else:
                print(f"{k:40s} {v:.4g}" if isinstance(v, float) else f"{k:40s} {v}")
