#!/usr/bin/env python3
"""V2 Chapter 4 -- Dispensers and separation systems: EOSAT-1 fit check.

  1. Mass against CDS Rev 14.1, EXOpod Nova 6U/6UXL and J-SSOD limits (H1). J-SSOD W6U limits
     are 10.2 kg (340.5 mm) and 10.8 kg (366.0 mm), JAXA JX-ESPC-101133 Rev E clause 2.1.5.
  2. Envelope: Z length against the 6U (340.5 mm) and 6UXL (365.9 mm) rails;
     rail section against the EXOpod nominal 100.0 x 226.3 mm.
  3. CG (S1 E-10) against the CDS 6U and EXOpod CG boxes, mapped to EOSAT-1 axes;
     dry CG and the CG shift of moving the battery (problem 2).
  4. Stowed inertia check (aocs.yaml tensor vs uniform box).
  5. Ejection: momentum, kinetic energy, separation after 120 s and at the timer;
     tip-off bound for an unguided offset impulse and the guided fraction that
     gives 10 deg/s; angular momentum at 10 deg/s.
  6. Problem answers (12U fit; 5 mm offset; 340.5 mm slot).
Run: python3 ch04_dispenser_fit.py
"""
import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
prop = yaml.safe_load((CFG / "subsystems/prop.yaml").read_text(encoding="utf-8"))
geom = yaml.safe_load((CFG / "geometry.yaml").read_text(encoding="utf-8"))
aocs = yaml.safe_load((CFG / "subsystems/aocs.yaml").read_text(encoding="utf-8"))
R = {}


def rec(k, v, unit, note=""):
    R[k] = {"value": v, "unit": unit, "note": note}


m = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
rec("mass.wet", round(m, 3), "kg", "prop.yaml")
for nm, lim in (("CDS 6U", 12.00), ("EXOpod Nova 6U", 14.0), ("EXOpod Nova 6UXL", 16.0),
                # JAXA JX-ESPC-101133 Rev E clause 2.1.5(1); 6.8 kg (used before 2026-12-15) is in no revision read
                ("J-SSOD W6U 366.0 mm", 10.8), ("J-SSOD W6U 340.5 mm", 10.2),
                ("J-SSOD in-line 6U, 1.33 kg/U x 6", 1.33 * 6)):
    rec(f"mass.margin[{nm}]", round(lim - m, 3), "kg", f"{100*(lim-m)/lim:+.1f} % of {lim:g} kg")

X, Y, Z = (1000 * s for s in geom["bus"]["size_m"])
rec("env.size", [round(X, 1), round(Y, 1), round(Z, 1)], "mm", "geometry.yaml")
rec("env.Z_minus_6U_rail", round(Z - 340.5, 1), "mm", "EXOpod 6U rail 340.5 mm (Exolaunch naming; CDS Rev 14.1 6U is 366.0 mm)")
rec("env.Z_minus_CDS_6U", round(Z - 366.0, 1), "mm", "CDS Rev 14.1 Appendix B drawing CDS-14-007: 6U rail 366.0 mm")
rec("env.Z_minus_6UXL_rail", round(Z - 365.9, 1), "mm", "6UXL 365.9 mm, tolerance +-0.5 mm")
rec("env.Y_minus_rail_width", round(Y - 226.3, 1), "mm", "EXOpod rail width 226.3 +-0.1 mm (geometry.yaml value rounded)")
rec("env.rail_standoff_Y", round((226.3 - 213.5) / 2, 2), "mm", "(226.3 - 213.5)/2, rail width seen from the +-Y faces")
rec("env.rail_standoff_X", round((100.0 - 87.2) / 2, 2), "mm", "(100.0 - 87.2)/2")
stack = 10.0          # S1 E-10: 10 mm stowed stack on +-Y; centroid at y = +-123 mm
y_out = 123.0 + stack / 2
rec("env.stowed_wing_outer_face", y_out, "mm", "S1 E-10 centroid 123 mm + half of 10 mm stack")
rec("env.stowed_wing_beyond_rail_plane", round(y_out - 226.3 / 2, 2), "mm", "against EXOpod 39.5 mm tabulated protrusion")
rec("env.wing_spare_vs_39.5", round(39.5 - (y_out - 226.3 / 2), 2), "mm", "if the 39.5 mm allowance applies to the +-Y faces")
# CG
cg = (0.0, -5.1, 0.4)        # S1 E-10 / NUMBERS H1b.1, wet, body frame, mm
box = (20.0, 45.0, 70.0)     # CDS Table 2 6U (Y +-2, X +-4.5, Z +-7 cm) mapped to EOSAT-1 X, Y, Z; EXOpod Table 2 same
rec("cg.wet", list(cg), "mm", "S1 E-10")
rec("cg.box_EOSAT_axes", list(box), "mm", "CDS Table 2 and EXOpod Table 2 mapped")
rec("cg.utilisation", [round(abs(c) / b * 100, 1) for c, b in zip(cg, box)], "%", "")
m_bat, d_move = 0.60, 30.0
rec("prob.cg_shift_battery_30mm", round(m_bat * d_move / m, 2), "mm", "0.60 kg x 30 mm / 12.378 kg")
rec("cg.dry_z_shift", round(-prop["propellant_mass_kg"] * 52.0 / prop["sc_dry_mass_kg"], 2), "mm",
    "propellant at z = +52 mm (S1 E-10) removed; S1 H1b.2 gives -1.7 mm")
# inertia check
I = aocs["mass_properties"]["inertia_kgm2"]
mi = aocs["mass_properties"]["mass_kg"]
bx, by, bz = geom["bus"]["size_m"]
box_I = (mi / 12 * (by ** 2 + bz ** 2), mi / 12 * (bx ** 2 + bz ** 2), mi / 12 * (bx ** 2 + by ** 2))
rec("I.config_diag", [I[0][0], I[1][1], I[2][2]], "kg m2", "aocs.yaml")
rec("I.uniform_box", [round(v, 3) for v in box_I], "kg m2", "m/12 (b^2 + c^2), 12.0 kg")
# ejection
v = 1.5
p_lin = m * v
rec("ej.momentum", round(p_lin, 1), "kg m/s", "12.378 kg x 1.5 m/s")
rec("ej.kinetic_energy", round(0.5 * m * v ** 2, 2), "J", "")
rec("ej.distance_120s", round(v * 120), "m", "straight-line, before orbital effects")
rec("ej.distance_1800s_straight", round(v * 1800), "m", "straight-line; Ch 13 CW gives 4 962 m along-track")
e = math.hypot(cg[0], cg[1]) / 1000
w_unguided = p_lin * e / I[0][0]
rec("tip.offset_in_XY", round(e * 1000, 2), "mm", "")
rec("tip.unguided_bound", round(math.degrees(w_unguided), 1), "deg/s", "omega = m v e / I_xx, whole impulse unguided")
rec("tip.guided_fraction_for_10dps", round(10 / math.degrees(w_unguided), 2), "-",
    "fraction of the impulse acting after the rails release that gives 10 deg/s")
rec("tip.H_at_10dps_about_X", round(I[0][0] * math.radians(10), 4), "N m s", "")
rec("tip.H_vs_wheel_axis_capacity", round(I[0][0] * math.radians(10) / 0.037, 1), "x",
    "against 0.037 N m s per X/Y axis of the wheel pyramid (aocs.yaml comment)")
# problem 3: 5 mm offset
rec("prob.tip_5mm_unguided", round(math.degrees(p_lin * 0.005 / I[0][0]), 1), "deg/s", "about X")
rec("prob.tip_5mm_unguided_aboutY", round(math.degrees(p_lin * 0.005 / I[1][1]), 1), "deg/s", "about Y")
rec("prob.guided_frac_5mm_X", round(10 / math.degrees(p_lin * 0.005 / I[0][0]), 2), "-", "")
rec("prob.guided_frac_5mm_Y", round(10 / math.degrees(p_lin * 0.005 / I[1][1]), 2), "-", "")
rec("prob.spring_20J_fraction", round(0.5 * m * v ** 2 / 20.0, 2), "-", "[ASSUMPTION 20 J stored]")
rec("prob.battery_moved_cg_y", round(cg[1] - m_bat * d_move / m, 2), "mm", "")
rec("prob.battery_moved_util", round(abs(cg[1] - m_bat * d_move / m) / 45 * 100, 1), "%", "")
rec("prob.12U_margin_pct", round(2.0 / 26.0 * 100, 1), "%", "")
rec("prob.12U_cg_util", [round(10/45*100), round(30/45*100), round(40/70*100)], "%", "CG (10,30,40) mm vs +-45/45/70")
# problem 1: 12U fit (24 kg assumed, EXOpod 12U 26.0 kg, CDS 12U 24.00 kg?)
rec("prob.12U_margin_EXOpod", round(26.0 - 24.0, 1), "kg", "[ASSUMPTION 24.0 kg spacecraft]; EXOpod 12U 26.0 kg")
(HERE / "ch04_results.json").write_text(json.dumps(R, indent=2))
w = max(len(k) for k in R)
for k, val in R.items():
    print(f"{k:<{w}}  {val['value']!s:>24} {val['unit']:<8} {val['note']}")
