#!/usr/bin/env python3
"""S8 Chapter 8: near-field / far-field boundaries for EOSAT-1 antenna tests.

For each radiating aperture of largest dimension D at wavelength lambda:
  reactive near-field boundary 0.62 sqrt(D^3 / lambda);
  Fraunhofer distance 2 D^2 / lambda (22.5 deg maximum phase error across D);
  practical far-field distance = max(2 D^2/lambda, 10 lambda, 10 D)  [ASSUMPTION:
  the book's test rule, combining the phase criterion with the reactive-coupling
  and amplitude-taper rules of thumb used in antenna ranges].
Check: the phase error at 2 D^2/lambda is computed from the exact path difference
sqrt(R^2 + (D/2)^2) - R and must be pi/8 to first order (22.5 deg).
Apertures: E1 patch alone (diagonal of 45.2 x 35.8 mm), patch with its 100 x 226 mm
face (geometry.yaml bus size), the whole 6U body (diagonal of 0.100 x 0.226 x 0.366 m),
the UHF dipole tip to tip (0.343 m, E8) and the dipole with the body.
Run: python3 analysis/ch08_far_field.py  (writes ch08_far_field.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE.with_suffix(".json")
C = 299_792_458.0


def main():
    ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))
    geo = yaml.safe_load(open(CFG / "geometry.yaml", encoding="utf-8"))
    bx, by, bz = geo["bus"]["size_m"]
    arm = next(a for a in geo["antennas"] if a["id"] == "uhf_dipole")["length_m"]
    lam_s = C / (ttc["dl_freq_mhz"] * 1e6)
    lam_u = C / (ttc["beacon"]["dl_freq_mhz"] * 1e6)
    cases = {
        "S-band patch alone": (math.hypot(45.2e-3, 35.8e-3), lam_s),
        "S-band patch on its +-Z face": (math.hypot(bx, by), lam_s),
        "S-band patch on the whole 6U": (math.sqrt(bx ** 2 + by ** 2 + bz ** 2), lam_s),
        "UHF dipole tip to tip": (2 * arm, lam_u),
        "UHF dipole on the whole 6U": (max(2 * arm, math.sqrt(bx ** 2 + by ** 2 + bz ** 2)), lam_u),
    }
    out = {}
    for name, (D, lam) in cases.items():
        r_fr = 2 * D ** 2 / lam
        r_nf = 0.62 * math.sqrt(D ** 3 / lam)
        r_prac = max(r_fr, 10 * lam, 10 * D)
        ph = 2 * math.pi / lam * (math.sqrt(r_fr ** 2 + (D / 2) ** 2) - r_fr)
        out[name] = {"D_m": D, "lambda_m": lam, "reactive_nf_m": r_nf, "fraunhofer_m": r_fr,
                     "ten_lambda_m": 10 * lam, "ten_D_m": 10 * D, "practical_m": r_prac,
                     "phase_err_at_fraunhofer_deg": math.degrees(ph),
                     "governing": ["2D^2/lambda", "10 lambda", "10 D"][[r_fr, 10 * lam, 10 * D].index(r_prac)]}
    json.dump(out, open(OUT, "w"), indent=1)
    for k, v in out.items():
        print(f"{k:32s} D {v['D_m']:.3f} m  NF {v['reactive_nf_m']:.3f}  2D2/l {v['fraunhofer_m']:.3f}  10l {v['ten_lambda_m']:.2f}  10D {v['ten_D_m']:.2f}  -> {v['practical_m']:.2f} m ({v['governing']}); phase {v['phase_err_at_fraunhofer_deg']:.2f} deg")


if __name__ == "__main__":
    main()
