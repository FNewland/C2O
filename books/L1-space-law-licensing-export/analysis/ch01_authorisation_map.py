#!/usr/bin/env python3
"""L1 Chapter 1: the EOSAT-1 authorisation map and regulatory calendar.

Back-schedules every authorisation and filing EOSAT-1 needs from T-0 (orbit.yaml
t0_epoch), places each against the ECSS phases and reviews of the D2 schedule
(books/D2-space-systems-engineering/EOSAT1_EXTENSIONS.md X-07, an [ASSUMPTION] of that
volume), and computes the slack between each regulatory deadline and the review
at which the evidence for it is frozen. Rules and their sources, all as of
1 December 2026:
  RR No. 9.1 (2024)       API not earlier than 7 years, preferably not later than 2 years before BIU
  RR No. 11.25 (2024)     notification not earlier than 3 years before BIU
  CPC-2-6-02 s. 5.2       licence application within 6 months after ISED sends the ITU filing
  CPC-2-6-02 s. 10        126-day service standard
  N2 cond. 9 (Apr 2026)   pre-operational -> operational modification >= 60 days before launch
  SOR/2007-66 s. 7        RSSSA decision within 180 days of a complete application
  N2 / CPC-2-6-02 s. 8.3  decommissioning notice >= 6 months before; final report <= 60 days after
  N2 annual report        due 31 March each year
Writes ch01_authorisation_map.json (used by figures/scripts/fig_L1_01_2_phase_map.py).
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
orbit = yaml.safe_load((REPO / "sim/configs/eosat1/orbit.yaml").read_text(encoding="utf-8"))
T0 = dt.datetime.fromisoformat(orbit["t0_epoch"].replace("Z", "+00:00")).date()
D = dt.date
day = dt.timedelta(days=1)


def add_years(d, y):
    try:
        return d.replace(year=d.year + y)
    except ValueError:
        return d.replace(year=d.year + y, day=28)


# D2 X-07 review schedule [ASSUMPTION of volume D2, back-planned from the same T-0]
REV = {"Phase B KO": D(2024, 1, 8), "SRR": D(2024, 3, 18), "PDR": D(2024, 7, 15), "CDR": D(2025, 3, 17),
       "QR": D(2026, 1, 19), "AR": D(2026, 5, 11), "ORR": D(2026, 6, 22), "FRR": D(2026, 7, 27),
       "LRR": D(2026, 8, 18), "T-0": T0, "CRR": D(2026, 9, 17), "ELR": D(2028, 8, 21)}
RESID_MEAN_YR = json.loads((Path(__file__).resolve().parent / "00_baseline_check.json").read_text(encoding="utf-8"))["H4"]["disposal_mean_yr"]  # H4 residual lifetime, mean activity (review: was hard-coded 1.51)
PHASES = [("0/A", D(2023, 1, 9), REV["Phase B KO"]),   # Phase 0/A start [ASSUMPTION: one year before B KO]
          ("B", REV["Phase B KO"], REV["PDR"]), ("C", REV["PDR"], REV["CDR"]), ("D", REV["CDR"], T0),
          ("E", T0, REV["ELR"]), ("F", REV["ELR"], REV["ELR"] + dt.timedelta(days=round(RESID_MEAN_YR * 365.25)))]


def phase_of(d):
    for name, a, b in PHASES:
        if a <= d < b:
            return name
    return "after F" if d >= PHASES[-1][2] else "before 0"


ops_licence_by = T0 - 60 * day
appl_latest_B = ops_licence_by - 126 * day                 # option B: latest application
itu_send_earliest_B = appl_latest_B - 183 * day             # filing at most 6 months before
api_pref_A = add_years(T0, -2)                              # option A: RR 9.1 "preferably"
appl_latest_A = api_pref_A + 183 * day                      # CPC 5.2 six-month coupling
rsssa_by = ops_licence_by - 180 * day
decom_notice_by = REV["ELR"] - dt.timedelta(days=183)
# Review 2026-12-03: decommissioning (last emission) taken from Chapter 13's operations calendar
# (EOO + 14 days, its assumption A4) so that Chapters 1 and 13 give one date for the final report.
_c13 = json.loads((Path(__file__).resolve().parent / "ch13_ops_calendar.json").read_text(encoding="utf-8"))
DECOM = dt.date.fromisoformat(_c13["decommissioning"])
final_report_by = DECOM + 60 * day
un_reg_target = T0 + 60 * day                               # [ASSUMPTION: operator target]

AUTH = [
    # id, authorisation, authority/instrument, date, rule, evidence frozen at review
    ("A1", "ITU advance publication (API) via ISED e-Submission, option A", "ISED / ITU BR; RR No. 9.1", api_pref_A, "T-0 - 2 yr (preferred latest)", "PDR"),
    ("A2", "ISED space station licence application, option A", "ISED; CPC-2-6-02", appl_latest_A, "API + 6 months", "CDR"),
    ("B1", "ITU filing via ISED e-Submission, option B (earliest)", "ISED / ITU BR; CPC-2-6-02 s. 5.2", itu_send_earliest_B, "application - 6 months", "QR"),
    ("B2", "ISED space station licence application, option B (latest)", "ISED; CPC-2-6-02 s. 10", appl_latest_B, "op. licence date - 126 d", "QR"),
    ("A3", "ITU notification, earliest", "ITU BR; RR No. 11.25", add_years(T0, -3), "T-0 - 3 yr", "PDR"),
    ("A4", "RSSSA operating licence, complete application", "GAC; RSSSA, SOR/2007-66 s. 7", rsssa_by, "op. licence date - 180 d", "CDR"),
    ("A5", "ISED licence pre-operational to operational", "ISED; N2", ops_licence_by, "T-0 - 60 d", "ORR"),
    ("A6", "Export classification of BOM and software; permits for shipment", "GAC (EIPA, ECL); US DDTC/BIS for US-origin items", REV["AR"], "before shipment [ASSUMPTION: ship after AR]", "AR"),
    ("A7", "Launch-provider payload data for FAA payload review", "launch operator; 14 CFR 450.43", REV["AR"], "launch contract [ASSUMPTION: by AR]", "AR"),
    ("A8", "SSA service registration in force", "ISED; N2 / SMSE-009-26 D4", ops_licence_by, "before operations [ASSUMPTION: with A5]", "ORR"),
    ("A9", "Registration data to CSA for the UN Register", "CSA / Permanent Mission; Registration Convention Art. IV", un_reg_target, "as soon as practicable [ASSUMPTION: T-0 + 60 d]", "CRR"),
    ("A10", "First ISED annual report after launch", "ISED; N2", D(T0.year + 1, 3, 31), "31 March", "CRR"),
    ("A11", "Decommissioning notice to ISED", "ISED; N2, CPC-2-6-02 s. 8.3", decom_notice_by, "ELR - 6 months", "ELR"),
    ("A12", "Final debris-mitigation report to ISED", "ISED; N2", final_report_by, "decommissioning + 60 d", "ELR"),
]
rows = []
for aid, name, who, date, rule, gate in AUTH:
    g = REV.get(gate, T0)
    rows.append({"id": aid, "authorisation": name, "authority": who, "date": date.isoformat(), "rule": rule,
                 "phase": phase_of(date), "gate": gate, "gate_date": g.isoformat(),
                 "days_deadline_after_gate": (date - g).days})

checks = {
    "T0_minus_API_pref_days": (T0 - api_pref_A).days,
    "appl_B_days_before_T0": (T0 - appl_latest_B).days,
    "appl_A_days_before_T0": (T0 - appl_latest_A).days,
    "appl_A_earlier_than_B_days": (appl_latest_B - appl_latest_A).days,
    "itu_send_B_months_before_T0": round((T0 - itu_send_earliest_B).days / 30.44, 1),
    "rsssa_days_before_T0": (T0 - rsssa_by).days,
    "matches_NUMBERS_H5": {"ops": ops_licence_by.isoformat() == "2026-06-21", "appl": appl_latest_B.isoformat() == "2026-02-15",
                           "itu": itu_send_earliest_B.isoformat() == "2025-08-16", "rsssa": rsssa_by.isoformat() == "2025-12-23"},
}
# Numbers for the end-of-chapter problems
slip = D(2027, 3, 15)                                         # P1.7: launch slips to 15 March 2027
p_ops = slip - 60 * day
probs = {
    "P1.7_T0": slip.isoformat(),
    "P1.7_ops_licence_by": p_ops.isoformat(),
    "P1.7_ised_application_by": (p_ops - 126 * day).isoformat(),
    "P1.7_rsssa_complete_by": (p_ops - 180 * day).isoformat(),
    "P1.7_api_preferably_by": add_years(slip, -2).isoformat(),
    "P1.7_api_plus_6mo_application_by": (add_years(slip, -2) + 183 * day).isoformat(),
    "P1.3_consultation_to_decision_days_header": (D(2026, 4, 1) - D(2024, 12, 13)).days,
    "P1.3_consultation_to_decision_days_metadata": (D(2026, 6, 23) - D(2024, 12, 13)).days,
    "P1.4_D19_binding_from_header": add_years(D(2026, 4, 1), 2).isoformat(),
    "P1.4_D19_binding_from_metadata": add_years(D(2026, 6, 23), 2).isoformat(),
    "P1.4_ambiguity_days": (add_years(D(2026, 6, 23), 2) - add_years(D(2026, 4, 1), 2)).days,
}
out = {"T0": T0.isoformat(), "problems": probs, "reviews_D2_X07": {k: v.isoformat() for k, v in REV.items()},
       "phases": [{"phase": p, "start": a.isoformat(), "end": b.isoformat()} for p, a, b in PHASES],
       "authorisations": rows, "checks": checks}
(HERE / "ch01_authorisation_map.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
for r in rows:
    print(f"{r['id']:4s} {r['date']}  phase {r['phase']:4s} gate {r['gate']:4s} {r['days_deadline_after_gate']:+5d} d  {r['authorisation']}")
print(json.dumps(checks, indent=1)); print(json.dumps(probs, indent=1))
