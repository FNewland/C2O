#!/usr/bin/env python3
"""Chapter 14 -- an explicitly UNOFFICIAL self-assessment of EOSAT-1 against the published
framework of the Space Sustainability Rating (SSR2021: Letizia et al., 8th European Conference
on Space Debris, 2021). Module weights, Mission Index formulae (alpha = 10, beta = 50,
gamma = 3, w_a = 4 w_r), collision-avoidance levels, data-sharing points and verifiability
factors are those printed in SSR2021. Everything the rating body computes itself (capacity,
detectability and tracking simulations, tier thresholds) is replaced by stated assumptions.
The real rating is awarded by its operator and may differ.

Mission Index proxy: the environmental index I is taken proportional to the expected
area-time product (cross-section x years in orbit; NUMBERS.md H6), so that the relative index
I_r = I / I_ref is a ratio of area-time products. Reference mitigation scenario
[ASSUMPTION]: the same mission compliant with the 25-year guideline, which for EOSAT-1 is
natural decay (14.15 yr at solar minimum < 25 yr). Capacity-normalised absolute index
I_hat [ASSUMPTION: 1e-4 central, 1e-5 to 1e-3 range] unless Chapter 10's output provides it.
Writes ch14_ssr_self_assessment.json.
"""
import json
import math
from pathlib import Path

from _l2base import base

HERE = Path(__file__).resolve().parent

# ---- SSR2021 constants
W = {"MI": 0.50, "DIT": 0.15, "CA": 0.15, "DS": 0.15, "STD": 0.05}
WA, WR = 0.4, 0.1                 # w_a = 4 w_r, w_a + w_r = 0.5
ALPHA, BETA, GAMMA = 10.0, 50.0, 3.0
VF = {"assertion": 0.5, "assertion_with_docs": 0.6, "public_release": 0.8, "authority": 1.0}

# Data-sharing points (SSA, upon request, network, public), SSR2021 table
DS_POINTS = {
    "ca_contact_info": (10, 10, 12, 12), "contact_hours": (3, 3, 3, 4),
    "response_time_guarantee": (1, 2, 2, 1), "ephemeris_incl_manoeuvres": (12, 8, 15, 15),
    "covariance": (6, 5, 6, 6), "covariance_validation": (1, 2, 3, 3),
    "launch_vehicle_timing": (3, 1, 1, 2), "mass": (4, 3, 4, 4),
    "manoeuvrability_status": (5, 5, 6, 6), "manoeuvrability_capability": (3, 2, 3, 3),
    "operational_status": (5, 5, 6, 6), "autonomous_trigger_criteria": (5, 3, 5, 5),
    "planned_autonomous_manoeuvres": (5, 3, 5, 5), "emergency_stop_procedures": (2, 2, 3, 3),
}
NOT_APPLICABLE = {"autonomous_trigger_criteria", "planned_autonomous_manoeuvres",
                  "emergency_stop_procedures"}   # EOSAT-1 has no autonomous manoeuvres
AUD = ("ssa", "request", "network", "public")


def s_abs(ihat):
    return min(1.0, max(0.0, 0.5 - math.log10(ihat) / ALPHA - (ihat - 1.0) / BETA))


def s_rel(ir):
    return 1.0 - ir ** GAMMA


def mission_index(ir, ihat):
    return max(WA * s_abs(ihat) + WR * s_rel(ir), 0.0)


def ds_score(shared):
    """shared: dict item -> set of audiences. Audiences additive [ASSUMPTION]."""
    earned = possible = 0
    for item, pts in DS_POINTS.items():
        if item in NOT_APPLICABLE:
            continue
        possible += sum(pts)
        earned += sum(p for a, p in zip(AUD, pts) if a in shared.get(item, set()))
    return earned, possible


def main():
    h0, B, A = 513e3, 77.9, 0.07
    L = {"nat_mean": base.lifetime_circular(h0, B, 1.0),
         "nat_min": base.lifetime_circular(h0, B, base.SOLMIN),
         "res_mean": base.lifetime_eccentric(h0, 390e3, B, 1.0),
         "res_min": base.lifetime_eccentric(h0, 390e3, B, base.SOLMIN)}
    act = 2.0
    P = 0.92                                                  # X-6

    def atp(life):
        return A * (act + life)

    def expected_atp(P_d, res, nat):
        return P_d * atp(res) + (1 - P_d) * atp(nat)

    ir = {}
    for case in ("mean", "min"):
        ref = atp(L[f"nat_{case}"])
        ir[case] = {"planned_P092": expected_atp(P, L[f"res_{case}"], L[f"nat_{case}"]) / ref,
                    "ideal_P1": atp(L[f"res_{case}"]) / ref}

    ihat_c, ihat_rng = 1e-4, (1e-5, 1e-3)
    MI = {c: mission_index(ir[c]["planned_P092"], ihat_c) for c in ("mean", "min")}

    # options for Problem 1 (Mission Index sensitivity), solar-minimum case
    def ir_opt(P_d, hp_km):
        res = base.lifetime_eccentric(h0, hp_km * 1e3, B, base.SOLMIN)
        return expected_atp(P_d, res, L["nat_min"]) / atp(L["nat_min"]), res
    opts = {}
    for name, (Pd, hp) in {"baseline_P092_390": (0.92, 390), "P099_390": (0.99, 390),
                           "P092_300": (0.92, 300), "P099_300": (0.99, 300),
                           "no_disposal": (0.0, 390)}.items():
        r, res = ir_opt(Pd, hp)
        opts[name] = {"Ir": round(r, 3), "Sr": round(s_rel(r), 3),
                      "MI": round(mission_index(r, ihat_c), 3), "residual_solmin_yr": round(res, 2)}

    # DIT [ASSUMPTION: tiers chosen by judgement; the SSR body computes D and T by simulation]
    D = 1.0          # probability of radar detection >= 75 % for a 0.37 m object at 513 km
    T = (0.5 + 0.5 + 1.0) / 3   # orbital coverage 25-60 %, angular-arc tier 0.5, revisit < 6 h
    Q = 0.5          # questionnaire: identifiable via shared ephemeris; no retroreflector (X-7)
    DIT = (D + T + Q) / 3
    # CA: three elements, levels cumulative Low 2, Medium 3, High 4 (max 9 each)
    lvl = {"none": 0, "low": 2, "medium": 5, "high": 9}
    ca_elems = {"orbital_state_knowledge": "medium", "availability_to_coordinate": "medium",
                "capability_to_coordinate": "medium"}
    CA = sum(lvl[v] for v in ca_elems.values()) / 27.0
    # Data sharing: case A (SSA provider and on request), case B (adds public release)
    base_items = ["ca_contact_info", "contact_hours", "ephemeris_incl_manoeuvres", "mass",
                  "manoeuvrability_status", "manoeuvrability_capability", "operational_status",
                  "launch_vehicle_timing"]
    shareA = {k: {"ssa", "request"} for k in base_items}
    shareB = {k: {"ssa", "request", "public"} for k in base_items}
    shareB["covariance"] = {"ssa", "request"}
    eA, pos = ds_score(shareA)
    eB, _ = ds_score(shareB)
    DS = {"A": eA / pos, "B": eB / pos}
    # Standards [ASSUMPTION: equal weight per applicable item; mandatory -> score, voluntary -> bonus]
    std_items = {"debris_guidelines_IADC": "mandatory", "LTS_guidelines": "voluntary",
                 "verifiable_standard_or_law": "mandatory", "CCSDS_products": "voluntary"}
    STD = sum(1 for v in std_items.values() if v == "mandatory") / len(std_items)
    STD_bonus_items = sum(1 for v in std_items.values() if v == "voluntary")

    def total(case_ds, f, case="mean"):
        mods = {"MI": MI[case] / W["MI"], "DIT": DIT, "CA": CA, "DS": DS[case_ds], "STD": STD}
        contrib = {k: W[k] * mods[k] * f for k in mods}
        return mods, contrib, sum(contrib.values())

    res = {}
    for label, ds_case, fkey in [("A_assertion", "A", "assertion"),
                                 ("A_docs", "A", "assertion_with_docs"),
                                 ("B_public", "B", "public_release"),
                                 ("B_authority", "B", "authority")]:
        mods, contrib, tot = total(ds_case, VF[fkey])
        res[label] = {"factor": VF[fkey], "module_scores": {k: round(v, 3) for k, v in mods.items()},
                      "weighted_contrib": {k: round(v, 4) for k, v in contrib.items()},
                      "total": round(tot, 3)}
    # Hand check of case A_assertion: explicit sum written out
    m = res["A_assertion"]["module_scores"]
    hand = 0.5 * (0.5 * m["MI"] + 0.15 * m["DIT"] + 0.15 * m["CA"] + 0.15 * m["DS"] + 0.05 * m["STD"])
    out = {
        "lifetimes_yr": {k: round(v, 2) for k, v in L.items()},
        "atp_m2yr": {"nat_mean": round(atp(L["nat_mean"]), 3), "res_mean": round(atp(L["res_mean"]), 3),
                     "nat_min": round(atp(L["nat_min"]), 3), "res_min": round(atp(L["res_min"]), 3),
                     "expected_mean_P092": round(expected_atp(P, L["res_mean"], L["nat_mean"]), 3),
                     "expected_min_P092": round(expected_atp(P, L["res_min"], L["nat_min"]), 3)},
        "Ir": {c: {k: round(v, 3) for k, v in d.items()} for c, d in ir.items()},
        "Sr": {c: round(s_rel(ir[c]["planned_P092"]), 3) for c in ir},
        "Sa_central_ihat_1e-4": round(s_abs(ihat_c), 3),
        "Sa_range": [round(s_abs(x), 3) for x in ihat_rng],
        "MI_weighted": {c: round(v, 3) for c, v in MI.items()},
        "MI_range_mean": [round(mission_index(ir["mean"]["planned_P092"], x), 3) for x in ihat_rng],
        "mission_index_options_solmin": opts,
        "DIT": {"D": D, "T": round(T, 3), "Q": Q, "score": round(DIT, 3)},
        "CA": {"elements": ca_elems, "points": sum(lvl[v] for v in ca_elems.values()),
               "score": round(CA, 3)},
        "DS": {"earned_A": eA, "earned_B": eB, "possible": pos,
               "score_A": round(DS["A"], 3), "score_B": round(DS["B"], 3)},
        "STD": {"items": std_items, "score": STD, "bonus_items": STD_bonus_items},
        "external_services_bonus": 0,
        "totals": res,
        "check_hand_total_A_assertion": round(hand, 3),
        "raise_A_to_B_public": round(res["B_public"]["total"] - res["A_assertion"]["total"], 3),
    }
    # ---- Problem answers
    r1, rp300 = base.RE + h0, base.RE + 300e3
    dv300 = math.sqrt(base.MU / r1) - math.sqrt(base.MU * (2 / r1 - 2 / (r1 + rp300)))
    # compliant-but-minimal operator: registration and ephemeris to the SSA provider only,
    # low levels in every CA element, assertion only
    eM, _ = ds_score({"ca_contact_info": {"ssa"}, "ephemeris_incl_manoeuvres": {"ssa"}})
    CA_min = 3 * lvl["low"] / 27.0
    tot_min = 0.5 * (MI["mean"] + 0.15 * DIT + 0.15 * CA_min + 0.15 * (eM / pos) + 0.05 * STD)
    # retroreflector added (Q 0.5 -> 1.0), case B public
    DIT_rr = (D + T + 1.0) / 3
    tot_rr = res["B_public"]["total"] + 0.15 * (DIT_rr - DIT) * VF["public_release"]
    ir090 = expected_atp(0.90, L["res_mean"], L["nat_mean"]) / atp(L["nat_mean"])
    out["problems"] = {
        "p1_dv_513_to_300km_perigee_m_s": round(dv300, 2),
        "p1_dv_share_of_capability_pct": round(100 * dv300 / 0.964 / 354.3, 1),
        "p1_arcs": round(dv300 / (0.0776 * 0.964), 0),
        "p1_former_dv_excess_over_capability_m_s": round(dv300 - 66.9, 1),
        "p3_compliant_minimal_DS_earned": eM, "p3_compliant_minimal_CA": round(CA_min, 3),
        "p3_compliant_minimal_total": round(tot_min, 3),
        "p6_Sa_ihat_1e-3": round(s_abs(1e-3), 3), "p6_Sa_ihat_1e-2": round(s_abs(1e-2), 3),
        "p6_Sa_ihat_1": round(s_abs(1.0), 3), "p6_Sa_ihat_10": round(s_abs(10.0), 3),
        "p7_Ir_P090_mean": round(ir090, 3), "p7_Sr_P090_mean": round(s_rel(ir090), 3),
        "p8_DIT_with_retroreflector": round(DIT_rr, 3),
        "p8_total_B_public_with_retroreflector": round(tot_rr, 3),
    }
    # ---- Second route: Chapter 10's fragmentation-weighted relative index (if available)
    f10 = HERE / "ch10_footprint.out.json"
    if f10.exists():
        r10 = json.loads(f10.read_text())["results"]["F3"]["relative_index_Pd0.92"]
        out["check_ch10_relative_index"] = {
            "Ir_ch10": r10, "Ir_proxy_mean": round(ir["mean"]["planned_P092"], 3),
            "Sr_ch10": round(s_rel(r10), 3),
            "dSr": round(s_rel(ir["mean"]["planned_P092"]) - s_rel(r10), 3),
            "dTotal_caseA": round(0.5 * WR * (s_rel(ir["mean"]["planned_P092"]) - s_rel(r10)), 4)}
    (HERE / "ch14_ssr_self_assessment.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
