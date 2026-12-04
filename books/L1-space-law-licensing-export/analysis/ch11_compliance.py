#!/usr/bin/env python3
"""L1 Chapter 11 -- EOSAT-1 project compliance register, RACI consistency check and
records-retention dates.

Run:  python3 books/L1-space-law-licensing-export/analysis/ch11_compliance.py
Writes analysis/ch11_compliance.json and analysis/ch11_register.csv and prints a report.

tools/compliance (TOOLS.md section 2.4) does not exist yet in tools/ (checked 2026-12-01), so
this script stands in for `c2o-compliance register`: a hand-coded rules list, each item with a
SOURCES.md key, an owner, the evidence, and the ECSS review by which it must close.

Checks
  - every register item has a source key present in SOURCES.md or SOURCES_ch09/ch10/ch11.md;
  - every RACI task has exactly one Accountable and at least one Responsible role;
  - counts per gate sum to the register length;
  - retention dates: EAR 15 CFR 762.6 five years from the latest relevant event, computed
    from T-0, the active phase and the residual lifetime (00_baseline_check.json H4).
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parent
base = json.loads((HERE / "00_baseline_check.json").read_text())

GATES = ["MDR", "SRR", "PDR", "CDR", "QR/AR", "ORR", "Ops", "ELR"]   # ECSS reviews + operations

# id, obligation (short), source key, owner, evidence, gate, status
REG = [
    ("C-01", "Screen team members, visitors and partners before access to controlled technology", "GAC-EBC-HB", "ECO", "screening record per person", "MDR", "open"),
    ("C-02", "Adopt a publication and release-review procedure", "GAC-ECL-GUIDE-26", "CE", "approved procedure", "MDR", "open"),
    ("C-03", "Set the records-retention rule for export and licensing files", "US-EAR", "ECO", "retention schedule", "MDR", "open"),
    ("C-04", "Decide whether Controlled Goods Program registration is needed", "PSPC-CGP", "ECO", "written determination", "SRR", "open"),
    ("C-05", "Visitor and laboratory access procedure (intangible transfers)", "GAC-EBC-HB", "CE", "procedure; access log", "SRR", "open"),
    ("C-06", "ITU advance publication information filed through ISED", "ITU-RR-24", "CE", "API reference from ISED", "PDR", "open"),
    ("C-07", "Classify every bill-of-materials item (ECL, and CCL/USML for US-origin parts)", "GAC-ECL-GUIDE-26", "CE", "classification worksheet per item", "PDR", "open"),
    ("C-08", "Export review of the simulator configuration before publication", "GAC-ECL-GUIDE-26", "ECO", "release decision record", "PDR", "open"),
    ("C-09", "Article 21 PFD compliance demonstration (finding L1-DR on E-5)", "ITU-RR-24", "SE", "analysis; design change record", "PDR", "finding"),
    ("C-10", "UHF beacon service decision (amateur or space operation)", "IARU-INFO", "SE", "decision record", "PDR", "finding"),
    ("C-11", "Debris mitigation plan for the ISED application", "ISED-SMSE-009-26", "SE", "plan; lifetime analysis", "PDR", "open"),
    ("C-12", "ISED space station licence application", "ISED-CPC-2-6-02", "CE", "application; ISED acknowledgement", "CDR", "open"),
    ("C-13", "RSSSA operating licence application", "CA-RSSSR", "CE", "application; GAC acknowledgement", "CDR", "open"),
    ("C-14", "System Participant and ground-station service agreements", "GAC-RSSSA-GUIDE", "PI", "signed agreements", "CDR", "open"),
    ("C-15", "Re-entry casualty expectation for the disposal plan", "CA-RSSSR", "SE", "casualty analysis (L2)", "CDR", "finding"),
    ("C-16", "Supplier export documents and re-export conditions on file", "US-ITAR", "ECO", "supplier statements; licences", "CDR", "open"),
    ("C-17", "Launch services agreement: liability, cross-waiver and insurance clauses", "US-14CFR440", "Legal", "counsel's review memo", "CDR", "open"),
    ("C-18", "Technical-data exchange plan with launch broker and provider", "US-EAR", "CE", "data exchange log", "CDR", "open"),
    ("C-19", "Payload information for the launch provider's FAA payload review", "US-14CFR450", "CE", "payload data package", "CDR", "open"),
    ("C-20", "Verify emission cessation by telecommand on the flight model", "ITU-RR-24", "SE", "test report", "QR/AR", "open"),
    ("C-21", "Export permit or exemption record for shipment to the launch site", "CA-EIPA", "ECO", "permit or exemption record", "QR/AR", "open"),
    ("C-22", "ISED licence moved to operational at least 60 days before launch", "ISED-N2", "CE", "ISED notice", "ORR", "open"),
    ("C-23", "Registration information to Global Affairs Canada after launch", "UN-REG", "CE", "submission copy", "Ops", "open"),
    ("C-24", "Annual reports and fees under licence conditions", "ISED-N2", "CE", "report copies; receipts", "Ops", "open"),
    ("C-25", "Decommissioning notice to ISED six months ahead", "ISED-CPC-2-6-02", "CE", "notice copy", "ELR", "open"),
    ("C-26", "Close-out: registry update and records archive", "UN-REG", "CE", "archive index", "ELR", "open"),
]

# RACI for the ten recurring compliance tasks of Figure 11.1
ROLES = ["PI", "CE", "SE", "SL", "OPS", "ECO", "Legal"]
RACI = {
    "Screen people":            {"PI": "I", "CE": "R", "SE": "-", "SL": "C", "OPS": "-", "ECO": "A", "Legal": "-"},
    "Classify BOM items":       {"PI": "I", "CE": "R", "SE": "C", "SL": "R", "OPS": "-", "ECO": "A", "Legal": "-"},
    "Release review (paper/code)": {"PI": "C", "CE": "R", "SE": "C", "SL": "R", "OPS": "-", "ECO": "A", "Legal": "-"},
    "Spectrum filings":         {"PI": "A", "CE": "R", "SE": "C", "SL": "C", "OPS": "I", "ECO": "-", "Legal": "-"},
    "RSSSA application":        {"PI": "A", "CE": "R", "SE": "C", "SL": "C", "OPS": "C", "ECO": "C", "Legal": "C"},
    "Launch contract review":   {"PI": "A", "CE": "C", "SE": "C", "SL": "-", "OPS": "-", "ECO": "C", "Legal": "R"},
    "Export permits for shipment": {"PI": "I", "CE": "R", "SE": "-", "SL": "-", "OPS": "-", "ECO": "A", "Legal": "-"},
    "Compliance register upkeep": {"PI": "A", "CE": "R", "SE": "C", "SL": "C", "OPS": "C", "ECO": "I", "Legal": "I"},
    "Licence reporting in ops": {"PI": "A", "CE": "R", "SE": "-", "SL": "-", "OPS": "R", "ECO": "-", "Legal": "-"},
    "Records and audit":        {"PI": "I", "CE": "R", "SE": "-", "SL": "-", "OPS": "-", "ECO": "A", "Legal": "C"},
}

# team scenario (EXTENSIONS_ch11.md X11-1, an assumption)
TEAM = {"canadian_citizens": 14, "permanent_residents": 3, "international_students": 7, "visitors_per_year": 10}


def source_keys() -> set[str]:
    keys = set()
    for f in [VOL / "SOURCES.md", *sorted(HERE.glob("SOURCES_ch*.md"))]:
        keys |= set(re.findall(r"\*\*([A-Z0-9][A-Z0-9\-\.]+)\*\*", f.read_text()))
    return keys


def main() -> dict:
    keys = source_keys()
    missing = [r[0] for r in REG if r[2] not in keys]
    per_gate = Counter(r[5] for r in REG)
    per_owner = Counter(r[3] for r in REG)
    status = Counter(r[6] for r in REG)
    cum = []
    run = 0
    for g in GATES:
        run += per_gate.get(g, 0)
        cum.append((g, per_gate.get(g, 0), run, round(100 * run / len(REG))))
    raci_ok = {t: (sum(v == "A" for v in row.values()) == 1 and any(v == "R" for v in row.values()))
               for t, row in RACI.items()}
    a_count = Counter(next(r for r, v in row.items() if v == "A") for row in RACI.values())

    # retention: EAR 762.6, five years after the latest relevant event
    t0 = dt.date(2026, 8, 20)
    ship = dt.date.fromisoformat(next(e["date"] for e in json.loads((HERE / "ch08_export.json").read_text())["C8.6"]["events"]
                                      if e["event"].startswith("Flight unit shipped")))   # Chapter 8 launch-campaign timeline
    c13 = json.loads((HERE / "ch13_ops_calendar.json").read_text())   # Chapter 13 operations calendar
    eom = dt.date.fromisoformat(c13["EOO"])                            # end of operations (2-year active phase)
    reentry_solmin = dt.date.fromisoformat(c13["reentry_solmin"])      # after the disposal burn, solar minimum

    def plus5(d: dt.date) -> dt.date:
        try:
            return d.replace(year=d.year + 5)
        except ValueError:
            return d.replace(year=d.year + 5, day=28)

    retention = {"shipment": ship.isoformat(), "retain_to_from_shipment": plus5(ship).isoformat(),
                 "end_of_mission": eom.isoformat(), "reentry_solar_min": reentry_solmin.isoformat(),
                 "retain_to_from_reentry": plus5(reentry_solmin).isoformat(),
                 "span_years_shipment_to_final": round((plus5(reentry_solmin) - ship).days / 365.25, 1)}

    team_total = TEAM["canadian_citizens"] + TEAM["permanent_residents"] + TEAM["international_students"]
    out = {
        "register_items": len(REG), "missing_source_keys": missing,
        "per_gate": {g: per_gate.get(g, 0) for g in GATES}, "cumulative": cum,
        "per_owner": dict(per_owner), "status": dict(status),
        "closed_by_PDR_pct": next(c[3] for c in cum if c[0] == "PDR"),
        "closed_by_CDR_pct": next(c[3] for c in cum if c[0] == "CDR"),
        "raci_ok": raci_ok, "raci_all_ok": all(raci_ok.values()), "accountable_counts": dict(a_count),
        "team": TEAM, "team_total": team_total,
        "team_needing_individual_review": TEAM["permanent_residents"] + TEAM["international_students"],
        "retention": retention,
        "team_review_fraction_pct": round(100 * (TEAM["permanent_residents"] + TEAM["international_students"]) / team_total),
        "problem_11_6": {"total": 30, "review": 4 + 8, "pct": round(100 * 12 / 30)},
        "per_gate_items": {g: [r[0] for r in REG if r[5] == g] for g in GATES},
        "checks": {"gate_sum_equals_items": sum(per_gate.values()) == len(REG)},
    }
    with open(HERE / "ch11_register.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "obligation", "source", "owner", "evidence", "gate", "status"])
        w.writerows(REG)
    return out


if __name__ == "__main__":
    o = main()
    (HERE / "ch11_compliance.json").write_text(json.dumps(o, indent=1))
    print(f"Register items {o['register_items']}; missing keys {o['missing_source_keys']}")
    print("Per gate:", o["per_gate"]); print("Cumulative:", o["cumulative"])
    print("Per owner:", o["per_owner"], "Status:", o["status"])
    print("RACI all ok:", o["raci_all_ok"], o["accountable_counts"])
    print("Team:", o["team_total"], "needing review:", o["team_needing_individual_review"])
    print("Retention:", o["retention"]); print("Checks:", o["checks"])
