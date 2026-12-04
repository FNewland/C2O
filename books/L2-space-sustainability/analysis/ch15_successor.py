#!/usr/bin/env python3
"""Chapter 15 -- design changes for a successor (EOSAT-2) and Problem 2 (36 m/s remaining).

Inputs: Chapter 6 unit reliabilities (WE 6.5) and sail results (ch06_disposal_trade.out.json),
Chapter 7 depletion result (ch07_passivation.out.json), Chapter 10 area-time products
(ch10_footprint.out.json), the baseline integrator. Writes ch15_successor.json.
"""
import json
import math
from pathlib import Path

from scipy.optimize import brentq
from _l2base import base

HERE = Path(__file__).resolve().parent
RE, MU, B, H0 = base.RE, base.MU, 77.9, 513e3
UNITS = [0.960, 0.980, 0.990, 0.995, 0.995, 0.998]
P2 = math.prod(UNITS)
A = 0.07


def dv_perigee(h, hp):
    r1, rp = RE + h, RE + hp
    return math.sqrt(MU / r1) - math.sqrt(MU * (2 / r1 - 2 / (r1 + rp)))


def main():
    ch7 = json.loads((HERE / "ch07_passivation.out.json").read_text())
    ch7 = ch7.get("results", ch7)
    nat = {"mean": 4.95, "solmin": 14.15}
    out = {}
    # (1) passive sail backup in parallel with the propulsive chain
    out["sail_backup"] = {f"p_s_{p}": round(1 - (1 - P2) * (1 - p), 4) for p in (0.8, 0.875, 0.9)}
    # (2) depletion burn credited (Chapter 7): perigee 368 km, residual 1.12 / 3.19 yr
    dep = ch7["propellant"]
    res_dep = {"mean": dep["residual_life_after_depletion_mean_yr"],
               "solmin": dep["residual_life_after_depletion_solmin_yr"]}
    out["depletion_credited"] = {"perigee_km": dep["perigee_after_depletion_km"], **res_dep,
                                 "atp_mean": round(A * (2 + res_dep["mean"]), 3),
                                 "atp_solmin": round(A * (2 + res_dep["solmin"]), 3)}
    # (3) expected ATP (A = 0.07) for P = 0.92 baseline vs 0.99 with sail backup, solar min
    res390 = {"mean": 1.46, "solmin": 4.17}

    def eatp(P, case, res):
        return A * (2 + P * res[case] + (1 - P) * nat[case])
    out["expected_atp"] = {
        "baseline_P092_solmin": round(eatp(P2, "solmin", res390), 3),
        "backup_P099_solmin": round(eatp(0.99, "solmin", res390), 3),
        "backup_P099_depletion_solmin": round(eatp(0.99, "solmin", res_dep), 3),
        "baseline_P092_mean": round(eatp(P2, "mean", res390), 3),
        "backup_P099_depletion_mean": round(eatp(0.99, "mean", res_dep), 3)}
    # Problem 2: 36 m/s remaining at the end of year 2
    left_E1 = 36.0 - 7.56
    hp_E1 = brentq(lambda hp: dv_perigee(H0, hp) - left_E1, 200e3, H0 - 1)
    out["p2_36ms"] = {
        "dispose_now_margin_over_dv_m_s": round(36.0 - dv_perigee(H0, 390e3), 2),
        "below_reserve_by_m_s": round(38.0 - 36.0, 1),
        "E1_left_after_makeup_m_s": round(left_E1, 2),
        "E1_perigee_reachable_km": round(hp_E1 / 1e3, 1),
        "E1_residual_solmin_yr": round(base.lifetime_eccentric(H0, hp_E1, B, base.SOLMIN), 2),
        "E2_left_after_dv_to_390_from_497p6_m_s": round(36.0 - dv_perigee(497.6e3, 390e3), 2),
    }
    (HERE / "ch15_successor.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
