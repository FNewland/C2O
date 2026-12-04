#!/usr/bin/env python3
"""S1 Ch. 11 -- numerical answers to the end-of-chapter problems. Writes analysis/out/ch11_problems.json."""
from __future__ import annotations

import json
import math

from ch09_psd import G0, OUT, save
import ch11_spring_sizing as sp

DEG = math.pi / 180


def main():
    s = json.load(open(OUT / "ch11_spring_sizing.json"))
    d = json.load(open(OUT / "ch11_deploy_dynamics.json"))
    b = json.load(open(OUT / "ch11_burnwire.json"))
    t = json.load(open(OUT / "ch11_tipoff.json"))
    r = {}
    # P1 measured factors at the end of the inner travel
    tm = s["inner"]["Tmin_end_measured_factors_Nm"]
    r["p1"] = {"Tmin_meas_end_Nm": tm, "Tmin_theor_end_Nm": s["inner"]["Tmin_end_Nm"],
               "margin_meas": s["inner"]["spring"]["T_line_end_Nm"] / tm - 1}
    # P2 net torque for a 5 s, 90 deg deployment of the folded stack (rigid, constant torque)
    I = 2 * sp.M_PANEL * sp.L_PANEL**2 / 3
    net = 2 * (90 * DEG) * I / 5.0**2
    r["p2"] = {"I_kgm2": I, "net_torque_Nm": net, "spring_needed_Nm": net + sp.FR + sp.HA_INNER,
               "Tmin_Nm": s["inner"]["Tmin_max_Nm"]}
    # P3 line break strength for the WE 11.2 preload with factor 2
    r["p3"] = {"P_required_N": b["part_a"]["P_required_N"], "break_needed_N": 2 * b["part_a"]["P_required_N"],
               "P_required_Q25_N": b["part_a"]["P_required_Q25_N"], "break_needed_Q25_N": 2 * b["part_a"]["P_required_Q25_N"]}
    # P5 latch load at 5 mm radius from the outer-hinge latch torque
    lo = d["friction"]["latch"]["outer"]
    r["p5"] = {"dE_J": lo["dE_J"], "T_peak_Nm": lo["T_peak_latch_Nm"], "F_latch_5mm_N": lo["T_peak_latch_Nm"] / 0.005,
               "omega_rel": lo["omega_rad_s"]}
    # P7 detumble from 10 deg/s
    r["p7"] = {"t_10_s": t["w10"]["t_scaled_eff_s"], "orbits": t["w10"]["orbits_eff"], "t_lb_s": t["w10"]["t_lb_max_s"],
               "saving_s": t["saving_s"]}
    # P8 gravity moment of one panel about its hinge, horizontal hinge axis, against the end spring torque
    Mg = sp.M_PANEL * G0 * sp.L_PANEL / 2
    r["p8"] = {"M_gravity_panel_Nm": Mg, "M_gravity_two_panels_Nm": 2 * sp.M_PANEL * G0 * sp.L_PANEL,
               "T_spring_end_inner_Nm": s["inner"]["spring"]["T_line_end_Nm"],
               "ratio_single": Mg / s["inner"]["spring"]["T_line_end_Nm"]}
    save("ch11_problems", r)
    return r


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
