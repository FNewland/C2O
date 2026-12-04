#!/usr/bin/env python3
"""L1 Chapter 9 -- EOSAT-1 tested against other national regimes.

Run:  python3 books/L1-space-law-licensing-export/analysis/ch09_regimes.py
Writes analysis/ch09_regimes.json and prints a report.

Checks
  A. FCC streamlined small-satellite criteria, 47 CFR 25.122(b)-(c) (eCFR read 2026-12-01):
     numeric criteria tested against EOSAT-1 values from sim/configs/eosat1 and from
     analysis/00_baseline_check.json (H3 PFD, H4 lifetimes) and ch10_insurance_mpl.json (E_c).
  B. Total in-orbit lifetime = active phase + residual lifetime after disposal, for the
     2-year active phase (prop.yaml dV budget) and the 3-year design life (series baseline),
     and for the failed-disposal case (natural decay from 513 km).
  C. Regulatory lead times counted back from T-0 = 2026-08-20 for Canada (from H5), the UK
     (CAP2602: orbital licence application >= 6 months, >= 12 months if novel) and the US
     NOAA decision period (60 days, US-NOAA-2020); FAA MPL determination (90 days, 14 CFR 440.7).
  D. UK orbital licence application fees for problem 9.2 (CAP2602: GBP 6 500 per licence;
     separate entities each pay; joint SIA/OSA one charge).
  E. Bill C-28 elapsed times (LEGISinfo dates) for Figure 9.2.

Independent checks are printed with each block.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"

base = json.loads((HERE / "00_baseline_check.json").read_text())
c10 = json.loads((HERE / "ch10_insurance_mpl.json").read_text())

geom = yaml.safe_load((CFG / "geometry.yaml").read_text())
prop = yaml.safe_load((CFG / "subsystems" / "prop.yaml").read_text())
mission = yaml.safe_load((CFG / "mission.yaml").read_text())


def find_size(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "size_m":
                return v
            r = find_size(v)
            if r is not None:
                return r
    return None


size_m = find_size(geom)
min_dim_cm = round(min(size_m) * 100, 1)
wet_kg = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
alt_km = mission["orbit"]["altitude_km"]

H4 = base["H4"]
H3 = base["H3"]
worst_excess = max(p["excess_dB"] for row in H3["rows"] if row["pa"] == "NOMINAL" for p in row["points"])

# ---- B. lifetimes
ACTIVE = {"active_2yr_propyaml": 2.0, "design_life_3yr_baseline": 3.0}
life = {}
for name, a in ACTIVE.items():
    life[name] = {"mean": round(a + H4["disposal_mean_yr"], 2), "solar_min": round(a + H4["disposal_solmin_yr"], 2)}
life["failed_disposal_natural"] = {"mean": H4["natural_mean_yr"], "solar_min": H4["natural_solmin_yr"]}
LIMIT_25122_YR = 6.0
# largest active phase that keeps the solar-minimum total within 6 years
active_max_solmin = round(LIMIT_25122_YR - H4["disposal_solmin_yr"], 2)

# ---- A. 25.122 numeric tests
ec = c10["spacecdf"]["casualty_expectation"]
crit = [
    ("(b) number of space stations <= 10", 1, "<=", 10),
    ("(c)(2) in-orbit lifetime <= 6 yr, 2-yr active, solar min", life["active_2yr_propyaml"]["solar_min"], "<=", 6.0),
    ("(c)(2) in-orbit lifetime <= 6 yr, 3-yr design life, solar min", life["design_life_3yr_baseline"]["solar_min"], "<=", 6.0),
    ("(c)(2) in-orbit lifetime <= 6 yr, 3-yr design life, mean", life["design_life_3yr_baseline"]["mean"], "<=", 6.0),
    ("(c)(3)(i) altitude <= 600 km", alt_km, "<=", 600.0),
    ("(c)(8) casualty probability = 0", ec, "==", 0.0),
    ("(c)(11) smallest dimension >= 10 cm", min_dim_cm, ">=", 10.0),
    ("(c)(12) mass incl. propellant <= 180 kg", round(wet_kg, 2), "<=", 180.0),
]
ops = {"<=": lambda a, b: a <= b, ">=": lambda a, b: a >= b, "==": lambda a, b: a == b}
tests = [{"criterion": c, "eosat1": v, "op": op, "limit": lim, "pass": ops[op](v, lim)} for c, v, op, lim in crit]

# ---- C. lead times
T0 = dt.date(2026, 8, 20)


def months_back(d: dt.date, m: int) -> dt.date:
    y, mo = divmod(d.month - 1 - m, 12)
    return dt.date(d.year + y, mo + 1, d.day)


lead = {
    "T0": T0.isoformat(),
    "UK_orbital_apply_by_standard_6mo": months_back(T0, 6).isoformat(),
    "UK_orbital_apply_by_novel_12mo": months_back(T0, 12).isoformat(),
    "CA_ISED_apply_by": base["H5"]["calendar"]["ISED_application_by_(126d service standard)"],
    "CA_RSSSA_apply_by": base["H5"]["calendar"]["RSSSA_complete_application_by_(180d)"],
    "US_NOAA_complete_by_60d": (T0 - dt.timedelta(days=60)).isoformat(),
    "US_FAA_MPL_request_by_90d": (T0 - dt.timedelta(days=90)).isoformat(),
}
lead_days = {k: (T0 - dt.date.fromisoformat(v)).days for k, v in lead.items() if k != "T0"}

# ---- D. UK fees (problem 9.2): operator A holds one orbital licence covering both satellites,
# launch procurer B holds its own licence; worst case each satellite licensed separately.
FEE = 6500
fees = {"one_operator_licence_plus_procurer": 2 * FEE, "separate_licence_per_satellite_plus_procurer": 3 * FEE,
        "single_entity_joint_SIA_OSA": FEE}

# ---- E. Bill C-28
c28 = {"TC_interim_approach_announced": "2023-01-20", "TC_application_requirements_v0.4": "2025-04-30",
       "C28_first_reading": "2026-04-21", "LOP_legislative_summary": "2026-05-12",
       "C28_second_reading_and_referral": "2026-11-26", "as_of": "2026-12-01"}
d = {k: dt.date.fromisoformat(v) for k, v in c28.items()}
c28_days = {"first_to_second_reading": (d["C28_second_reading_and_referral"] - d["C28_first_reading"]).days,
            "interim_announcement_to_as_of_days": (d["as_of"] - d["TC_interim_approach_announced"]).days}
c28_days["interim_announcement_to_as_of_years"] = round(c28_days["interim_announcement_to_as_of_days"] / 365.25, 2)

# ---- F. jurisdiction trade for EOSAT-1 (scores 1-5 are the book's judgement, weights assumed)
CRITERIA = {  # weight, scores CA, US, UK
    "operator eligibility without a new legal entity": (0.30, {"CA": 5, "US": 1, "UK": 1}),
    "fit of debris and casualty evidence already held": (0.20, {"CA": 4, "US": 2, "UK": 4}),
    "insurance and indemnity burden": (0.15, {"CA": 4, "US": 4, "UK": 2}),
    "lead time and fees": (0.15, {"CA": 3, "US": 4, "UK": 3}),
    "regulatory certainty on 1 Dec 2026": (0.20, {"CA": 3, "US": 4, "UK": 4}),
}
wsum = round(sum(w for w, _ in CRITERIA.values()), 6)
trade = {j: round(sum(w * sc[j] for w, sc in CRITERIA.values()), 2) for j in ("CA", "US", "UK")}
# sensitivity: weight on eligibility at which the US would match Canada (others rescaled)
def score_with(weight_elig):
    rest = 1.0 - weight_elig
    base_rest = 1.0 - CRITERIA["operator eligibility without a new legal entity"][0]
    out_ = {}
    for j in ("CA", "US", "UK"):
        tot = weight_elig * CRITERIA["operator eligibility without a new legal entity"][1][j]
        for k, (w, sc) in CRITERIA.items():
            if k.startswith("operator eligibility"):
                continue
            tot += w * rest / base_rest * sc[j]
        out_[j] = tot
    return out_
w_eq = None
for i in range(0, 301):
    w = i / 1000
    sc_ = score_with(w)
    if sc_["CA"] >= sc_["US"]:
        w_eq = w
        break

# ---- G. extra derived values quoted in the chapter text and answers
c12 = json.loads((HERE / "ch12_debris.json").read_text())
c13 = json.loads((HERE / "ch13_ops_calendar.json").read_text())
reentry13 = dt.date.fromisoformat(c13["reentry_solmin"])
extra = {
    "active_max_mean_activity_yr": round(LIMIT_25122_YR - H4["disposal_mean_yr"], 2),
    "uk_novel_before_uk_standard_days": (dt.date.fromisoformat(lead["UK_orbital_apply_by_standard_6mo"]) - dt.date.fromisoformat(lead["UK_orbital_apply_by_novel_12mo"])).days,
    "rsssa_before_uk_standard_days": (dt.date.fromisoformat(lead["UK_orbital_apply_by_standard_6mo"]) - dt.date.fromisoformat(lead["CA_RSSSA_apply_by"])).days,
    "payload_data_to_provider_by_(MPL_minus_30d)": (dt.date.fromisoformat(lead["US_FAA_MPL_request_by_90d"]) - dt.timedelta(days=30)).isoformat(),
    "ch13_T0_to_reentry_solmin_yr": round((reentry13 - T0).days / 365.25, 2),
    "ch13_EOO_to_decommissioning_days": (dt.date.fromisoformat(c13["decommissioning"]) - dt.date.fromisoformat(c13["EOO"])).days,
    "ch12_4yr_perigee_km": c12["D3"]["target_4.0yr_solmin"]["perigee_km"],
    "ch12_4yr_dv_mps": c12["D3"]["target_4.0yr_solmin"]["dv_mps"],
    "dv_increase_for_4yr_mps": round(c12["D3"]["target_4.0yr_solmin"]["dv_mps"] - H4["dv_disposal_mps"], 2),
    "active_max_with_4yr_residual_yr": round(LIMIT_25122_YR - 4.0, 2),
    "margin_5yr_rule_solmin_yr": round(5.0 - H4["disposal_solmin_yr"], 2),
    "mass_pct_of_180": round(100 * wet_kg / 180.0, 1),
    "surviving_mass_kg_ch12": c12["D8"]["surviving_mass_kg"],
    "counted_pieces": c10["check"]["counted_pieces"],
    "human_area_floor_m2": c10["check"]["human_area_floor_m2"],
    "overshoot_2yr_active_yr": round(life["active_2yr_propyaml"]["solar_min"] - LIMIT_25122_YR, 2),
    "overshoot_3yr_design_yr": round(life["design_life_3yr_baseline"]["solar_min"] - LIMIT_25122_YR, 2),
}

out = {
    "eosat1": {"min_dimension_cm": min_dim_cm, "size_m": size_m, "wet_mass_kg": round(wet_kg, 2),
               "altitude_km": alt_km, "worst_pfd_excess_nominal_dB": worst_excess, "casualty_expectation": ec},
    "lifetimes_yr": life, "active_max_for_6yr_at_solar_min": active_max_solmin,
    "fcc_25122_tests": tests, "mass_ratio_to_180kg": round(wet_kg / 180.0, 4),
    "extra": extra,
    "lead_times": lead, "lead_days_before_T0": lead_days,
    "uk_fees_gbp": fees,
    "trade": {"criteria": {k: {"w": w, **sc} for k, (w, sc) in CRITERIA.items()}, "weight_sum": wsum,
              "scores": trade, "eligibility_weight_where_CA_overtakes_US": w_eq,
              "scores_with_zero_eligibility_weight": {k: round(v, 2) for k, v in score_with(0.0).items()}}, "c28": c28, "c28_days": c28_days,
    "checks": {
        "lifetime_sum_check": round(2.0 + H4["disposal_solmin_yr"], 2) == life["active_2yr_propyaml"]["solar_min"],
        "uk_6mo_days": lead_days["UK_orbital_apply_by_standard_6mo"],
        "uk_12mo_days_is_365": lead_days["UK_orbital_apply_by_novel_12mo"] == 365,
        "c28_check_days_by_month_sum": 9 + 31 + 30 + 31 + 31 + 30 + 31 + 26,  # Apr 21->30, May..Oct, Nov 1->26
    },
}

if __name__ == "__main__":
    (HERE / "ch09_regimes.json").write_text(json.dumps(out, indent=1))
    print("EOSAT-1:", out["eosat1"])
    print("Lifetimes:", life, "| active max for 6 yr at solar min:", active_max_solmin)
    for t in tests:
        print(f"  {t['criterion']:62s} {t['eosat1']!s:>10} {t['op']} {t['limit']:<6} {'PASS' if t['pass'] else 'FAIL'}")
    print("Lead:", lead, lead_days)
    print("UK fees:", fees)
    print("Extra:", extra)
    print("Trade:", trade, "weights sum", wsum, "CA>=US from eligibility weight", w_eq)
    print("C-28:", c28_days, "check", out["checks"])
