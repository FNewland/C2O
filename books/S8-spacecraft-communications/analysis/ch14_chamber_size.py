#!/usr/bin/env python3
"""Ch 14 - range distance and chamber size for EOSAT-1 antenna measurements.

Uses the far-field rule of Chapter 8 (analysis/ch08_far_field.py):
r = max(2 D^2 / lambda, 10 lambda, 10 D) [ASSUMPTION, the book's test rule], with the same
apertures (patch alone, patch on its face, whole 6U body; UHF dipole tip to tip 2 x 0.17 m;
dipole with body). Adds the chamber length (r + 1 m clearance at each end).
Checks: exact phase error at 2D^2/lambda (pi/8 to first order); agreement with
ch08_far_field.json to 1 mm.
"""
import json, math
from pathlib import Path
import yaml
H = Path(__file__).resolve().parent; REPO = H.parents[2]
CFG = REPO/"sim/configs/eosat1"
C = 299_792_458.0
ttc = yaml.safe_load(open(CFG/"subsystems/ttc.yaml", encoding="utf-8"))
geo = yaml.safe_load(open(CFG/"geometry.yaml", encoding="utf-8"))
bx, by, bz = geo["bus"]["size_m"]
arm = next(a for a in geo["antennas"] if a["id"] == "uhf_dipole")["length_m"]
ls, lu = C/(ttc["dl_freq_mhz"]*1e6), C/(ttc["beacon"]["dl_freq_mhz"]*1e6)
body = math.sqrt(bx**2+by**2+bz**2)
cases = {"S-band patch alone": (math.hypot(45.2e-3, 35.8e-3), ls),
         "S-band patch on its +-Z face": (math.hypot(bx, by), ls),
         "S-band patch on the whole 6U": (body, ls),
         "UHF dipole tip to tip": (2*arm, lu),
         "UHF dipole on the whole 6U": (max(2*arm, body), lu)}
out = {}
c8 = json.loads((H/"ch08_far_field.json").read_text()) if (H/"ch08_far_field.json").exists() else {}
for name, (D, lam) in cases.items():
    rf = 2*D*D/lam; r = max(rf, 10*lam, 10*D)
    gov = ["2D^2/lambda", "10 lambda", "10 D"][[rf, 10*lam, 10*D].index(r)]
    pe = 360*(math.sqrt(rf**2+(D/2)**2)-rf)/lam
    out[name] = dict(D_m=D, lambda_m=lam, r_2D2_m=rf, r_10lam_m=10*lam, r_10D_m=10*D, r_required_m=r,
                     governing=gov, chamber_length_m=r+2.0, phase_err_deg_at_rff=pe,
                     agrees_ch08=(abs(c8[name]["practical_m"]-r) < 1e-3) if name in c8 else None)
print(json.dumps(out, indent=1))
Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1))
