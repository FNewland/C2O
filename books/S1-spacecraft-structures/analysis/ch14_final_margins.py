#!/usr/bin/env python3
"""S1 Ch. 14 WE 14.3 -- margins of the critical elements recomputed after correlation (KM 1.2 -> 1.0).

Reads the Phase B margins written by the chapter scripts (out/ch04..ch11 JSON) and the updated model of
ch14_correlation.py.  For a margin MoS = A / (F x L) - 1 with F = KQ KP KM FOS (KLD), lowering KM from 1.2 to 1.0
and scaling the load by r gives MoS' = (1 + MoS) x 1.2 / r - 1.  This is exact for strength and buckling margins.
For slip and separation margins, where the preload enters unfactored, the same expression is conservative (the
true margin is higher), as shown in the chapter.  Elements loaded by the imager's random response take
r = sqrt(f_imager,updated / 300 Hz) (Miles on the flat 0.04 g^2/Hz plateau, same Q); QS-loaded elements r = 1.
Writes analysis/out/ch14_final_margins.json.
"""
from __future__ import annotations
import json, math, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; OUT = HERE / "out"
subprocess.run([sys.executable, str(HERE / "ch14_correlation.py")], check=True, capture_output=True)
J = lambda n: json.loads((OUT / f"{n}.json").read_text())
c4, c5, c6, c7, c14 = J("ch04_factor_chain"), J("ch05_beams"), J("ch06_plates"), J("ch07_joints"), J("ch14_correlation")
c11 = None
f_im_upd = 300.0 * math.sqrt(c14["update_scale"]["k_imager"])
r_im = math.sqrt(f_im_upd / 300.0)
KM_RATIO = 1.2 / 1.0
E = [  # element, chapter/WE, load source, Phase B MoS, kind
    ("Rail-end bearing, 10 g axial (yield)", "Ch. 4 WE 4.3", "QS", c4["WE4_3"]["MoS"]["phaseB_test"]["MoS_y"], "strength"),
    ("Rail bending, 17 g lateral X (yield)", "Ch. 5 WE 5.2", "QS", c5["WE5.1"]["cases"]["x"]["MoS_y_rail"], "strength"),
    ("Side-frame web shear, 17 g lateral X (yield)", "Ch. 5 WE 5.2", "QS", c5["WE5.1"]["cases"]["x"]["MoS_y_web"], "strength"),
    ("Side-frame column between ribs, 10 g axial (buckling)", "Ch. 5 WE 5.3", "QS", c5["WE5.2"]["columns"]["rib_pitch_122mm"]["MoS_buckling"], "strength"),
    ("Propulsion-module strut, 10 g axial (yield)", "Ch. 5 WE 5.1", "QS", c5["WE5.4"]["MoS_y"], "strength"),
    ("-Z deck, ribbed 1.5 + 10.5 mm, under the imager (yield)", "Ch. 6 WE 6.4", "imager", c6["WE6.3"]["designs"]["ribbed_1.5+10.5"]["MoS_y"], "strength"),
    ("Imager joint, lateral case (separation)", "Ch. 7 WE 7.1", "imager", c7["WE7.1"]["cases"]["lateral"]["MoS_separation"], "preload"),
    ("Wing hinge-bracket screws, mu = 0.20 (slip)", "Ch. 7 WE 7.3", "QS", c7["WE7.3"]["MoS_slip"]["mu_0.20"], "preload"),
    ("Wing hinge-bracket screws (shear, ultimate)", "Ch. 7 WE 7.3", "QS", c7["WE7.3"]["MoS_shear_ult"], "strength"),
    ("Capacitor staking bond", "Ch. 7 WE 7.4", "board random", c7["WE7.4"]["MoS_bond"], "strength"),
]
f_w_ratio = math.sqrt(c14["update_scale"]["k_wing"])          # stowed-wing frequency ratio after update
r_wing = math.sqrt(f_w_ratio)                                     # random load ~ sqrt(f) on the flat plateau
if c11 is None:
    c11 = J("ch11_burnwire")
if c11 and "part_a" in c11:
    E.append(("Wing tie line, factor 2 on breaking load (no K_M)", "Ch. 11 WE 11.2", "wing random", c11["part_a"]["MoS_line"], "noKM"))
rows = []
for name, we, src, m0, kind in E:
    r = r_im if src == "imager" else (r_wing if src == "wing random" else 1.0)
    m1 = (1 + m0) * (1.0 if kind == "noKM" else KM_RATIO) / r - 1
    rows.append({"element": name, "source": we, "load": src, "MoS_phaseB": m0, "load_ratio": r, "MoS_correlated": m1, "kind": kind})
# check against Ch. 4's own correlated value for the rail end
check_rail = c4["WE4_3"]["MoS"]["correlated_test"]["MoS_y"]
# random-derived lateral load in Y (Ch. 13 WE 13.4) on the Ch. 5 rail, Y case
c13 = J("ch13_test_levels")
ry = c13["primary_mode"]["y_Q10"]["ratio"]
m_rail_y = c5["WE5.1"]["cases"]["y"]["MoS_y_rail"]
res = {"f_imager_updated_Hz": f_im_upd, "r_imager": r_im, "f_wing_ratio": f_w_ratio, "r_wing": r_wing, "rows": rows, "check_rail_ch4_correlated": check_rail,
       "rail_y_random": {"MoS_phaseB_QS": m_rail_y, "load_ratio_random_over_QS": ry,
                         "MoS_phaseB_random": (1 + m_rail_y) / ry - 1, "MoS_correlated_random": (1 + m_rail_y) * KM_RATIO / ry - 1},
       "ch11_present": c11 is not None}
OUT.joinpath("ch14_final_margins.json").write_text(json.dumps(res, indent=2))
for r_ in rows:
    print(f"{r_['element'][:55]:55s} {r_['MoS_phaseB']:8.2f} -> {r_['MoS_correlated']:8.2f} (r={r_['load_ratio']:.3f})")
print("check rail", check_rail, "f_im", f_im_upd, res["rail_y_random"])
