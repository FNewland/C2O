#!/usr/bin/env python3
"""S1 Ch. 12 WE 12.4 -- thermo-elastic tilt of the imager bracket against the pixel IFOV.

Inputs: payload.yaml (pixel pitch 5.5 um, focal length 84.5 mm, 8192 px), orbit.yaml
(altitude), aocs.yaml (FINE_POINT pointing sigma), Al 6061-T6 CTE 23.6e-6 /K and
Ti-6Al-4V 8.6e-6 /K (typical, App. A).  Geometry of the bracket is an ASSUMPTION
(E-13 gives only the material and the four M3 fasteners).
Writes analysis/out/ch12_thermoelastic.json.
"""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
OUT = HERE / "out"


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def main():
    pay, orb, aocs = load("subsystems/payload.yaml"), load("orbit.yaml"), load("subsystems/aocs.yaml")
    pitch = pay["pixel_pitch_um"] * 1e-6
    fl = pay["focal_length_mm"] * 1e-3
    ifov = pitch / fl
    alt = None
    for k in ("altitude_km", "mean_altitude_km"):
        if k in orb:
            alt = float(orb[k]) * 1e3
    if alt is None:
        alt = 513e3                                     # orbit.yaml / series baseline 513 km
    gsd = alt * ifov
    sig_fp_deg = 0.007                                  # aocs.yaml FINE_POINT pointing_sigma_deg (read below)
    txt = (CFG / "subsystems/aocs.yaml").read_text()
    import re
    m = re.search(r"FINE_POINT:\s*\{[^}]*pointing_sigma_deg:\s*([0-9.]+)", txt)
    if m:
        sig_fp_deg = float(m.group(1))
    sig_fp = math.radians(sig_fp_deg)

    a_al, a_ti = 23.6e-6, 8.6e-6
    # Case A: lateral gradient across the bracket. Two bolt lines w apart, standoff height H;
    # one side dT warmer -> differential growth alpha*dT*H over base w -> tilt.
    H, w = 0.020, 0.070                                  # ASSUMPTION: 20 mm standoff; 70 mm bolt square (Ch. 7, S1-X7-01)
    dT_lat = 10.0                                        # ASSUMPTION (plan WE 12.4; S2 to confirm)
    tilt_A = a_al * dT_lat * H / w
    # Case B: through-thickness gradient in the deck under the bracket (bimetal bending).
    t_deck, L = 0.012, 0.070                             # 12 mm ribbed -Z deck (Ch. 6/7), 70 mm span under the bracket
    dT_thk = 1.0                                         # ASSUMPTION: 1 K across 3 mm
    kappa = a_al * dT_thk / t_deck
    tilt_B = kappa * L / 2                               # slope at the end of a freely curving span, symmetric
    tilt_B3 = a_al * dT_thk / 0.003 * L / 2              # same gradient on a 3 mm plain deck (comparison)
    # Case C: uniform soak; a symmetric bracket does not tilt.  A 1 % difference between the
    # standoff heights of the two bolt lines (machining) gives tilt = alpha dT (asym H) / w.
    dT_soak, asym = 30.0, 0.01                           # ASSUMPTION
    tilt_C = a_al * dT_soak * (asym * H) / w
    out = {}
    for k, t in (("A_lateral", tilt_A), ("B_through_thickness", tilt_B), ("C_soak_asym", tilt_C), ("B_3mm_plain_deck", tilt_B3)):
        out[k] = {"tilt_urad": t * 1e6, "pixels": t / ifov, "ground_shift_m": t * alt,
                  "frac_finepoint_sigma": t / sig_fp}
    # dT that produces one pixel in case A
    dT_one_px = ifov * w / (a_al * H)
    return {"ifov_urad": ifov * 1e6, "alt_km": alt / 1e3, "gsd_m": gsd, "fine_point_sigma_urad": sig_fp * 1e6,
            "fine_point_sigma_deg": sig_fp_deg, "cases": out, "dT_one_pixel_caseA_K": dT_one_px,
            "inputs": {"H_m": H, "w_m": w, "dT_lat_K": dT_lat, "t_deck_m": t_deck, "L_m": L, "dT_thk_K": dT_thk,
                       "dT_soak_K": dT_soak, "asym": asym, "alpha_al": a_al, "alpha_ti": a_ti}}


if __name__ == "__main__":
    r = main()
    OUT.mkdir(exist_ok=True)
    (OUT / "ch12_thermoelastic.json").write_text(json.dumps(r, indent=2))
    print(json.dumps(r, indent=1))
