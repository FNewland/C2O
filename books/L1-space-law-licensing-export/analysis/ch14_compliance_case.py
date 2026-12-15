#!/usr/bin/env python3
"""L1 Chapter 14 -- the EOSAT-1 compliance case: register, calendar, critical path, evidence.

Run:  python3 books/L1-space-law-licensing-export/analysis/ch14_compliance_case.py
Reads 00_baseline_check.json, ch12_debris.json, ch13_ops_calendar.json.
Writes analysis/ch14_compliance_case.json, analysis/ch14_register.md and ch14_register.csv
(Appendix B prints the register table; Figure 14.1 draws the Gantt rows).

Programme dates: D2 EOSAT1_EXTENSIONS X-07 review schedule (back-planned from T-0); regulatory
rules: NUMBERS.md H5 and the Chapter 13 calendar. No legal determination is made here: the
register records obligations, the evidence an engineer can produce and the open items.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
base = json.loads((HERE / "00_baseline_check.json").read_text(encoding="utf-8"))
c12 = json.loads((HERE / "ch12_debris.json").read_text(encoding="utf-8"))
c13 = json.loads((HERE / "ch13_ops_calendar.json").read_text(encoding="utf-8"))
D = dt.timedelta
d = dt.date.fromisoformat

T0 = d(c13["T0"])
REV = {"Phase B kick-off": d("2024-01-08"), "SRR": d("2024-03-18"), "PDR": d("2024-07-15"),
       "CDR": d("2025-03-17"), "QR": d("2026-01-19"), "AR": d("2026-05-11"), "ORR": d("2026-06-22"),
       "FRR": d("2026-07-27"), "LRR": d("2026-08-18"), "CRR": d("2026-09-17"), "ELR": d("2028-08-21"),
       "MCR": d("2028-10-16")}

cal = base["H5"]["calendar"]
api_pref = d(cal["RR9.1_API_preferably_by"])
isedop = d(cal["ISED_op_licence_by_T0_minus_60d"])
ised_app = d(cal["ISED_application_by_(126d service standard)"])
itu_after = d(cal["ISED_application_no_later_than_6mo_after_ITU_filing_so_filing_after"])
rsssa_app = d(cal["RSSSA_complete_application_by_(180d)"])

# Two front-end plans (Ch 1 plan A / plan B; Ch 14.2): plan A files the API by the RR 9.1 preferred date and so must
# lodge the ISED application within the CPC-2-6-02 six-month window after it; "late" uses H5.
plan_early = {"API (ITU filing via ISED)": api_pref, "ISED application by": api_pref + D(days=183),
              "ISED licence (pre-operational) expected": api_pref + D(days=183 + 126)}
plan_late = {"API (ITU filing via ISED) no earlier than": itu_after, "ISED application by": ised_app,
             "API lead before BIU (years)": round((T0 - itu_after).days / 365.25, 2)}
latest_starts = {"RSSSA complete application": rsssa_app, "ISED application": ised_app,
                 "ISED pre-op to operational switch": isedop,
                 "RSSSA proposed-launch report": T0 - D(days=45)}
critical = min(latest_starts, key=latest_starts.get)
float_days = {k: (v - REV["CDR"]).days for k, v in latest_starts.items()}

# --------------------------------------------------------------------------- register
h1, h2, h3 = base["H1"], base["H2"], base["H3"]
D1 = c12["D1"]
F = "finding"
REG = [
    # id, area, obligation, source, as-of, gate, owner, evidence, EOSAT-1 status, status class
    ("R01", "Framework", "Authorisation map and compliance register kept from Phase 0", "UN-OST Art. VI; ISED-CPC-2-6-02; CA-RSSSA", "2026-12-01", "MDR", "Compliance engineer", "Register (this table); Fig 1.2; pending law watched: consultations SMSE-010-26 and SPB-007-26 (§5.3.7)", "Kept; this appendix", "closed"),
    ("R02", "Spectrum", "Links inside allocations of RR Art. 5 (S-band 2 025-2 110 / 2 200-2 290 MHz, space operation / EESS)", "ITU-RR-24 Art. 5", "RR 2024", "SRR", "TT&C lead", "Allocation analysis (Ch 4)", "S-band compliant", "closed"),
    ("R03", "Spectrum", "UHF beacon service status at 437.5 MHz (No. 1.56, No. 5.282, IARU criteria)", "ITU-RR-24; IARU-INFO", "RR 2024", "PDR", "TT&C lead + compliance", "Service analysis and trade (Ch 6); an amateur route would still need the space station licence and a licensed control station (§6.4)", "Fails amateur tests as an integral TT&C function", F),
    ("R04", "Spectrum", "Emission designators and necessary bandwidth (App. 1)", "ITU-RR-24 App. 1", "RR 2024", "PDR", "TT&C lead", "H2: " + ", ".join(L["designator"] for L in h2["links"][:3]), "Computed", "closed"),
    ("R05", "Spectrum", "PFD at the Earth's surface within RR Table 21-4", "ITU-RR-24 No. 21.16", "RR 2024", "PDR", "TT&C lead", "H3 PFD sweep (Ch 4)", f"Exceeds by {h3['nominal_backoff_needed_dB']['S-band HIGH']}-{h3['nominal_backoff_needed_dB']['S-band SAFE']} dB at NOMINAL", F),
    ("R06", "Spectrum", "Cessation of emissions by telecommand", "ITU-RR-24 No. 22.1", "RR 2024", "CDR", "TT&C + FSW", "TC catalogue: TTC_PA_OFF, EPS_TRANSPONDER_TX, TTC_BEACON_TX_OFF; EOL-002", "One cessation path for the beacon", "planned"),
    ("R07", "Spectrum", "No transmitter re-enabled by a power reset; positive command to re-enable", "IARU-CTRL", "Rev. 27 (2010)", "CDR", "FSW lead", "Requirement + FlatSat test", "Beacon comes up on at boot", "open"),
    ("R08", "ITU", "Advance publication (No. 9.1) through ISED; CR/420 specific-data practice", "ITU-RR-24 No. 9.1; ITU-CR420; ISED-CPC-2-6-02", "2026", "PDR", "Compliance engineer", f"API data sheet (App. E); preferred by {api_pref}", "Plan A or B not ruled", "planned"),
    ("R09", "ITU", "Notification (Art. 11) and bringing into use within 7 years of API (No. 11.44)", "ITU-RR-24 Nos. 11.25, 11.44", "RR 2024", "LRR", "Compliance engineer", f"Notification no earlier than {cal['RR11.25_notification_earliest']}", "Window computed", "planned"),
    ("R10", "ISED", "Space station licence application with Art. 5/21/22 demonstration and debris plan", "ISED-CPC-2-6-02", "Issue 7, Apr 2026", "CDR", "Compliance engineer", f"Application by {ised_app} (126-day standard)", "Blocked by R05 until the PFD is fixed", F),
    ("R11", "ISED", "Canadian direction and control: NGSO primary control facility and TT&C origination in Canada", "ISED-N2 s.4; ISED-CPC-2-6-02", "N2 24 Apr 2026", "PDR", "Ground segment lead", "MCC in Ottawa; foreign stations relay only [E-2]", "Meets with E-2 architecture", "closed"),
    ("R12", "ISED", "Licence moved from pre-operational to operational", "ISED-N2 s.9", "N2 24 Apr 2026", "ORR", "Compliance engineer", f"Request by {isedop}", "Date computed", "planned"),
    ("R13", "ISED", "Earth stations licensed (Iqaluit, Inuvik), a TT&C station also when it uses an amateur band; foreign stations authorised by their administrations", "ISED-N2 s.18; ISED-CPC-2-6-01 §§4.1, 5, 10", "N2 24 Apr 2026; Issue 6, Sep 2023", "ORR", "Ground segment lead", "Station licences (77-day standard) and site approvals (49 days), engineer-certified / provider attestations", "Provider evidence needed", "open"),
    ("R14", "ISED", "ITU cost recovery and coordination participation", "ISED-N2 s.10", "N2 24 Apr 2026", "PDR", "Mission manager", "Invoices", "With filing", "planned"),
    ("R15", "ISED", "Annual report and licence fee by 31 March", "ISED-N2 ss.19.2, 20; ISED-FEES-26", "N2 24 Apr 2026; fees 2026-27", "Phase E", "Mission manager", "Reports " + ", ".join(c13["annual_reports"]) + "; fee $981.39 a year on three bands at the 2026-27 minimum (band count to be confirmed, §5.3.5)", "Calendar set", "planned"),
    ("R16", "ISED", "Incident notice and 21-day written report", "ISED-N2 s.19.1", "N2 24 Apr 2026", "Phase E", "Flight director", "Anomaly process (O1 Ch 17)", "Process to link", "planned"),
    ("R17", "Debris", "Orbital-environment assessment within 30 km, recognised tool", "ISED-SMSE-009-26 D1-D3, D7", "Apr 2026", "CDR", "Flight dynamics", "DAS/DRAMA/MASTER run", "Tool run not done", "open"),
    ("R18", "Debris", "SSA service registration, ephemerides, 24/7 contact", "ISED-SMSE-009-26 D4-D5; ISED-N2 s.16", "Apr 2026", "LRR", "Flight dynamics", "Registration record", "Before launch", "planned"),
    ("R19", "Debris", "Collision probability < 0.001 (>10 cm) and < 0.01 (<10 cm) over operational life", "ISED-SMSE-009-26 D6", "Apr 2026", "CDR", "Flight dynamics", f"Screening {c12['D6']['pc_large']:.2e} / {c12['D6']['pc_small']:.2e}", "Screening passes by >2 orders; confirm with tool", "open"),
    ("R20", "Debris", "Conjunction assessment and avoidance plan", "ISED-SMSE-009-26 D8", "Apr 2026", "CDR", "Flight dynamics", "CAM procedure; dV budget 0.6 m/s (prop.yaml)", "Procedure exists in sim", "closed"),
    ("R21", "Debris", "Smallest dimension >= 10 cm (deployables excluded)", "ISED-SMSE-009-26 D9", "Apr 2026", "PDR", "Systems", f"geometry.yaml: {c12['D9']['smallest_dimension_cm']} cm", "At the limit", "closed"),
    ("R22", "Debris", "Disposal within 5 years of end of operational life", "ISED-SMSE-009-26 D10; ISED-N2 s.15", "Apr 2026", "CDR", "Flight dynamics", f"{D1['disposal_solmin_yr']:.2f} yr at solar minimum (CIRA-72 x 0.35)", "Margin smaller than model spread", F),
    ("R23", "Debris", "Probability of successful disposal >= 0.90", "ISED-SMSE-009-26 D11", "Apr 2026", "CDR", "PA / reliability", f"Illustrative block model {c12['D7']['P_disposal']}", "Not demonstrated", F),
    ("R24", "Debris", "Propulsion required above 600 km apogee", "ISED-SMSE-009-26 D15", "Apr 2026", "SRR", "Systems", "Apogee 530 km", "Not applicable; has propulsion", "n/a"),
    ("R25", "Debris", "Applicability of updated conditions (D19)", "ISED-SMSE-009-26 D19", "Apr 2026", "SRR", "Compliance engineer", "Bind launches from 1 April or 23 June 2028 (§12.2.4); T-0 2026-08-20", "Not bound; plans to them voluntarily", "closed"),
    ("R26", "Debris", "Decommissioning notice (6 months), final report (60 days), removal notice", "ISED-N2 ss.15, 19.3", "N2 24 Apr 2026", "ELR", "Flight director", f"Notice {c13['ELR']}; report {(d(c13['decommissioning']) + D(days=60)).isoformat()}", "Earlier than D2's ELR", F),
    ("R27", "RSSSA", "Operating licence: plans for disposal, command protection, data protection; design review reports", "CA-RSSSA; CA-RSSSR; GAC-RSSSA-GUIDE", "Guide v2.1", "CDR", "Compliance engineer", f"Complete application by {rsssa_app}", "Critical path; image size understated", "planned"),
    ("R28", "RSSSA", "Spatial resolution of each sensor mode and how it was calculated", "CA-RSSSR Sch. 1 item 13(f)", "2026", "CDR", "Payload lead", f"GSD {h1['gsd_nadir_m']} m, swath {h1['swath_spherical_km']} km (H1)", "Courseware swath differs", "closed"),
    ("R29", "RSSSA", "Disposal plan incl. casualty probability, impact area, hazardous materials", "CA-RSSSR Sch. 1 item 12", "2026", "CDR", "Flight dynamics + L2", f"Screening E_c {c12['D8']['casualty_expectation']:.1e} (assumed list)", "Awaits L2 (E-6)", "open"),
    ("R30", "RSSSA", "System participant agreements for foreign stations", "CA-RSSSA; GAC-RSSSA-GUIDE FAQ 17", "Guide v2.1", "CDR", "Ground segment lead", "Agreements with station providers", "To negotiate", "open"),
    ("R31", "RSSSA", "Contact person with Government of Canada security clearance", "CA-RSSSR s.12(a)", "2026", "CDR", "Mission manager", "Clearance record", "To nominate", "open"),
    ("R32", "RSSSA", "Launch report (45 d before), operational report (21 d after), incident reports (21 d)", "CA-RSSSR ss.15, 22, 23", "2026", "LRR", "Flight director", f"{(T0 - D(days=45)).isoformat()}; {c13['events'][4]['date']}", "Calendar set", "planned"),
    ("R33", "RSSSA", "Records 1 year; raw data held 15 months; notice before disposal", "CA-RSSSR ss.16, 17", "2026", "ORR", "Ground segment lead", "Archive design", "Close-out card omits it", F),
    ("R34", "RSSSA", "Disposal plan reviewed regularly; notice of discontinuation without delay", "CA-RSSSR s.12(d), (f)", "2026", "ELR", "Mission manager", "Annual review record", "Calendar set", "planned"),
    ("R35", "Export", "Classify spacecraft, BOM, ground software and technology (ECL 1-9.A.4, 5400, 5504; USML XV / 9A515)", "GAC-ECL-GUIDE-26; CA-ECL item 5400; US-ITAR; US-EAR", "Jan 2026 / Oct 2026", "PDR", "Compliance engineer + export office", "Classification records (Ch 8); sellers' end-user statements for bought units (§8.6.1)", "E-4 origins unverified; cooler (thermoelectric) and propulsion (iodine) closed", "open"),
    ("R36", "Export", "Export permit or exemption for shipment to the US launch site", "CA-EIPA; GAC-EBC-HB D.5", "2026", "AR", "Export office", "Permit / exemption record", "Before shipment", "planned"),
    ("R37", "Export", "US-origin content: ITAR §126.5 / EAR re-export conditions", "US-ITAR §126.5; US-EAR", "Oct 2026", "CDR", "Procurement", "Supplier classifications; General Export Permit No. 12 record for US-origin parts if the launch is outside the United States (§8.4.3)", "Depends on E-4", "open"),
    ("R38", "Export", "Technology releases: team members, visitors, publications, open simulator, storage on servers outside Canada", "GAC-ECL-GUIDE-26 GTN/GSN; GAC-NOTICE-1159; US-EAR Part 734", "2026", "Continuous", "Compliance engineer", "Release reviews (Ch 11); cloud storage checked against Notice No. 1159 (§8.6)", "Simulator repository not reviewed", "planned"),
    ("R39", "Launch", "Launching-State analysis; launch provider's licence and payload review evidence", "UN-LIAB Art. I; US-14CFR450 s.450.43", "Oct 2026", "LRR", "Mission manager", "Payload information package (Ch 9)", "Provider-led; FCC streamlined route not available", "planned"),
    ("R40", "Launch", "Launch-provider RF inhibits and timers", "CDS-14.1", "Rev 14.1", "AR", "Systems", "Inhibit test (V1)", "45-minute rule finding owned by V2", F),
    ("R41", "UN", "Registration through Canada (Art. IV particulars; res. 62/101)", "UN-REG; UN-RES62-101; UN-REGFORM", "2026", "CRR", "Compliance engineer", "Registration record (Ch 3)", "Altitude method to state", "planned"),
    ("R42", "Liability", "Liability, cross-waiver and insurance clauses in the launch agreement", "UN-LIAB; launch services agreement", "2026", "CDR", "University counsel", "Signed agreement", "Counsel decision", "open"),
    ("R43", "University", "Compliance roles, records and gates in the project plan", "GAC-EBC-HB; PSPC-CGP", "2026", "SRR", "Project manager", "Compliance plan (Ch 11)", "Plan exists", "closed"),
    ("R44", "Close-out", "Emissions ended and verified; registry updated after re-entry", "ITU-RR-24 No. 22.1; UN-REG Art. IV(3)", "2026", "MCR", "Flight director", "EOL-002, EOL-003", f"Tracking owner to {c13['reentry_solmin']}", "planned"),
]
DR = {"R03": "L1-DR-05", "R04": "L1-DR-04", "R05": "L1-DR-03", "R06": "L1-DR-07", "R07": "L1-DR-06",
      "R08": "L1-DR-01", "R10": "L1-DR-03", "R21": "L1-DR-18", "R22": "L1-DR-15; L1-DR-17", "R23": "L1-DR-16",
      "R26": "L1-DR-19", "R27": "L1-DR-09", "R28": "L1-DR-08", "R29": "L1-DR-13", "R33": "L1-DR-20",
      "R35": "L1-DR-10; L1-DR-11; L1-DR-21", "R38": "L1-DR-14", "R41": "L1-DR-02", "R39": "L1-DR-12"}
FIND_CLASS = {"R06", "R07", "R08", "R21", "R27", "R28", "R29", "R35", "R38", "R41"}
cols = ["id", "area", "obligation", "source", "as_of", "gate", "owner", "evidence", "eosat1_status", "class"]
rows = [dict(zip(cols, r)) for r in REG]
for r in rows:
    r["finding"] = DR.get(r["id"], "")
    if r["id"] in FIND_CLASS:
        r["class"] = "finding"
cols = cols + ["finding"]
counts_area = Counter(r["area"] for r in rows)
counts_class = Counter(r["class"] for r in rows)
counts_gate = Counter(r["gate"] for r in rows)

with open(HERE / "ch14_register.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
md = ["| ID | Area | Obligation | Source (as of) | Gate | Owner | Evidence | EOSAT-1 status | Finding |", "|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    md.append(f"| {r['id']} | {r['area']} | {r['obligation']} | {r['source']} ({r['as_of']}) | {r['gate']} | {r['owner']} | {r['evidence']} | {r['eosat1_status']} ({r['class']}) | {r['finding']} |")
(HERE / "ch14_register.md").write_text("\n".join(md) + "\n", encoding="utf-8")

# --------------------------------------------------------------------------- Gantt rows
G = [
    ("Programme", "Phase B", REV["Phase B kick-off"], REV["PDR"]),
    ("Programme", "Phase C", REV["PDR"], REV["CDR"]),
    ("Programme", "Phase D", REV["CDR"], T0),
    ("Programme", "Phase E", T0, d(c13["EOO"])),
    ("Programme", "Phase F (to final report)", d(c13["EOO"]), d(c13["decommissioning"]) + D(days=60)),
    ("ITU", "API window (7 yr .. preferred 2 yr)", d(cal["RR9.1_API_earliest"]), api_pref),
    ("ITU", "Notification window (from 3 yr)", d(cal["RR11.25_notification_earliest"]), T0),
    ("ITU", "API published (plan B) to bringing into use", itu_after, T0),
    ("ISED", "Application to licence (plan B, 126 d)", ised_app, ised_app + D(days=126)),
    ("ISED", "Operational licence", isedop, d(c13["decommissioning"])),
    ("RSSSA", "Decision period (180 d)", rsssa_app, rsssa_app + D(days=180)),
    ("RSSSA", "Licence held", rsssa_app + D(days=180), d(c13["decommissioning"])),
    ("Export", "Classification (PDR to CDR)", REV["PDR"], REV["CDR"]),
    ("Export", "Permit for shipment (AR to ship)", REV["AR"], T0 - D(days=60)),
    ("Debris", "Five-year window", d(c13["EOO"]), d(c13["five_year_limit"])),
    ("Debris", "Residual life, solar minimum", d(c13["decommissioning"]), d(c13["reentry_solmin"])),
]
gantt = [{"lane": a, "label": b, "start": s.isoformat(), "end": e.isoformat()} for a, b, s, e in G]
milestones = {k: v.isoformat() for k, v in REV.items()}
milestones.update({"T-0": T0.isoformat(), "ISED notice": c13["ELR"], "Re-entry (solar min)": c13["reentry_solmin"]})

# --------------------------------------------------------------------------- Appendix E specimen values
import math
c03 = json.loads((HERE / "ch03_registration.json").read_text(encoding="utf-8"))
c05 = json.loads((HERE / "ch05_filing.json").read_text(encoding="utf-8"))
caps = h3["pa_cap_for_compliance_W"]
specimen = {
    "eirp_nominal_dBW": [r for r in h3["rows"] if r["pa"] == "NOMINAL"][0]["eirp_dbw"],
    "eirp_capped_dBW": {k: round(10 * math.log10(v) + h3["sc_gain_dbi"], 1) for k, v in caps.items()},
    "max_pfd_as_configured": c05["API_PFD"]["max_pfd_nominal_SAFE_nadir_dBWm2_4kHz"],
    "itu_altitudes_km": [c05["C5.1"]["filed_perigee_km"], c05["C5.1"]["filed_apogee_km"]],
    "un_register": c03["recommended_registration"],
    "designators": c05["C5.2"]["designators"],
}
# stale-rule flag (Appendix A.5): any as-of field whose latest year is more than 12 months before 2026-12-01
import re as _re
stale = []
for r in rows:
    yrs = [int(y) for y in _re.findall(r"(19|20)\d\d", r["as_of"])] if False else [int(m.group(0)) for m in _re.finditer(r"(?:19|20)\d\d", r["as_of"])]
    if yrs and max(yrs) < 2025:
        stale.append({"id": r["id"], "as_of": r["as_of"], "source": r["source"]})
def _add_months(dd, m):
    import calendar
    y, mo = divmod(dd.month - 1 + m, 12)
    return dt.date(dd.year + y, mo + 1, min(dd.day, calendar.monthrange(dd.year + y, mo + 1)[1]))


cdr_slip = _add_months(REV["CDR"], 10)
problems = {"unisat_items_remaining": sum(1 for r in rows if r["area"] != "RSSSA"),
            "rsssa_items": counts_area["RSSSA"],
            "cdr_slipped_10mo": cdr_slip.isoformat(),
            "rsssa_float_after_slipped_cdr_days": (rsssa_app - cdr_slip).days,
            "n_findings_volume": 20}
crosstab = {}
for r in rows:
    crosstab.setdefault(r["area"], Counter())[r["class"]] += 1
R = {"area_by_class": {k: dict(v) for k, v in crosstab.items()}, "specimen": specimen, "problems": problems, "stale_rules": stale,
     "reviews": {k: v.isoformat() for k, v in REV.items()},
     "plan_early": {k: (v.isoformat() if isinstance(v, dt.date) else v) for k, v in plan_early.items()},
     "plan_late": {k: (v.isoformat() if isinstance(v, dt.date) else v) for k, v in plan_late.items()},
     "latest_starts": {k: v.isoformat() for k, v in latest_starts.items()},
     "critical_item": critical, "days_after_CDR": float_days,
     "rsssa_app_before_ised_app_days": (ised_app - rsssa_app).days,
     "early_ised_app_days_before_CDR": (REV["CDR"] - plan_early["ISED application by"]).days,
     "api_pref_days_after_PDR": (api_pref - REV["PDR"]).days,
     "n_register": len(rows), "by_area": dict(counts_area), "by_class": dict(counts_class), "by_gate": dict(counts_gate),
     "gantt": gantt, "milestones": milestones,
     "check_counts_sum": sum(counts_class.values())}
(HERE / "ch14_compliance_case.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
print(json.dumps({k: v for k, v in R.items() if k not in ("gantt",)}, indent=1))
