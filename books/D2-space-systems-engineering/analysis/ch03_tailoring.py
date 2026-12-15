#!/usr/bin/env python3
"""D2 Chapter 3 numbers: EOSAT-1 applicability matrix (3A), NPR 7123.1D Appendix H rows for
the 17 common technical processes (3B), the SEP margin policy table (3C), and the documents
ECSS-E-ST-10C Rev.1 Table A-1 expects at PDR, mapped onto EOSAT-1's combined document set.

Table A-1 rows were read from ECSS-E-ST-10C Rev.1 (15 February 2017) Annex A by column
position (the PDF text layout), and typed in below. The Appendix H process requirement IDs
(SE-07 ... SE-23 = NPR 7123.1D sections 3.2.2.1 ... 3.2.18.1) were read from NPR 7123.1D.

Usage: python3 ch03_tailoring.py [--json out.json]
"""
import argparse
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
from _former_prop import overlay as _former_overlay, FORMER_ISP_MEAN_S, FORMER_DV_LINES  # noqa: E402
import json
import pathlib
from collections import Counter

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ext = yaml.safe_load(open(HERE / "d2_extensions.yaml", encoding="utf-8"))

# ----------------------------------------------------------------------------- 3A
# status: A applicable as written, M applicable with modification, N not applicable
MATRIX = [
    ("M", "ECSS-M-ST-10C Rev.1", "Project planning and implementation", "M",
     "All phases and reviews kept; SRR and PDR each held; management, SE and PA plans merged into one project plan with three chapters"),
    ("M", "ECSS-M-ST-10-01C", "Organization and conduct of reviews", "M",
     "RID process and independent board kept; data packs generated from Git; one-day collocation"),
    ("M", "ECSS-M-ST-40C Rev.1", "Configuration and information management", "M",
     "Git tags as baselines, merge requests as change requests; CCB = SE + PA + PM; no separate CIDL document"),
    ("M", "ECSS-M-ST-60C", "Cost and schedule management", "M",
     "Master schedule and EVM at WBS level 2 monthly; no supplier cost reports below level 2"),
    ("M", "ECSS-M-ST-80C", "Risk management", "A", "5 x 5 register with owners and triggers as written"),
    ("E", "ECSS-E-ST-10C Rev.1", "System engineering general requirements", "M",
     "DRDs merged (DDF+DJF one file per review; RJF inside the requirement YAML); margin policy per SEP"),
    ("E", "ECSS-E-ST-10-02C Rev.1", "Verification", "M",
     "Protoflight model philosophy; VCD generated from the requirement set; verification by analysis in CI"),
    ("E", "ECSS-E-ST-10-03C Rev.1", "Testing", "M",
     "Protoflight levels and durations of the launch service agreement where they differ"),
    ("E", "ECSS-E-ST-10-04C Rev.1", "Space environment", "A", "Environment models as written (owner D3)"),
    ("E", "ECSS-E-ST-10-06C", "Technical requirements specification", "A",
     "Requirement characteristics of clause 8 enforced by the quality checker"),
    ("E", "ECSS-E-ST-10-09C", "Reference coordinate system", "A", "Body and orbit frames of geometry.yaml"),
    ("E", "ECSS-E-ST-10-24C Rev.1", "Interface management", "M",
     "IRD and ICD combined per interface; IDD replaced by the as-built configuration files"),
    ("E", "ECSS-E-AS-11C", "Technology readiness levels (ISO 16290)", "A", "TRL assessment of every unit at SRR, PDR, CDR"),
    ("E", "ECSS-E-ST-20C Rev.2", "Electrical and electronic", "M",
     "Bus, grounding and EMC clauses applied; EMC tested at spacecraft level only"),
    ("E", "ECSS-E-ST-31C", "Thermal control general requirements", "M",
     "Model correlation against the protoflight thermal-vacuum test only"),
    ("E", "ECSS-E-ST-32C Rev.1", "Structural general requirements", "M",
     "Factors of safety and model checks applied; no structural qualification model"),
    ("E", "ECSS-E-ST-35C Rev.1", "Propulsion general requirements", "M",
     "Applied to the procured thruster through its supplier's data; no pressure vessel since ECR-006 (solid iodine)"),
    ("E", "ECSS-E-ST-40C", "Software general requirements", "M",
     "Flight software criticality category assessed; reviews merged with system reviews"),
    ("E", "ECSS-E-ST-50C Rev.2", "Communications", "A", "S-band link and protocol choices recorded as written"),
    ("E", "ECSS-E-ST-60-30C", "Satellite AOCS requirements", "M",
     "Performance and stability clauses applied to a catalogue AOCS suite"),
    ("E", "ECSS-E-ST-70C", "Ground systems and operations", "M",
     "Operations preparation and ORR kept; simulator used as operations validation facility"),
    ("E", "ECSS-E-ST-70-41C", "Telemetry and telecommand packet utilization (PUS)", "A",
     "EOSAT-1 flies PUS services; mission tailoring of service subtypes in the TM/TC database"),
    ("Q", "ECSS-Q-ST-10C Rev.1", "Product assurance management", "M",
     "PA plan as a chapter of the project plan; PA manager independent of the PM"),
    ("Q", "ECSS-Q-ST-10-09C Rev.1", "Nonconformance control system", "M",
     "Single-level MRB (PA + SE + supplier); NCR log in the issue tracker"),
    ("Q", "ECSS-Q-ST-20C Rev.2", "Quality assurance", "M", "Inspection points at integration only"),
    ("Q", "ECSS-Q-ST-30C Rev.1", "Dependability", "M", "System-level FMECA; derating (ECSS-Q-ST-30-11C) kept for OBC, PDM and battery protection (D4)"),
    ("Q", "ECSS-Q-ST-40C Rev.1", "Safety", "M", "Hazard analysis for the battery and the iodine thruster only"),
    ("Q", "ECSS-Q-ST-60C Rev.4", "EEE components", "M",
     "EEE-INST-002 Level 2 for OBC, PDM and battery protection, Level 3 with upscreening elsewhere (D4); bought units by evaluation dossier"),
    ("Q", "ECSS-Q-ST-70C Rev.2", "Materials, mechanical parts and processes", "M",
     "Declared materials list and outgassing screening only"),
    ("Q", "ECSS-Q-ST-80C", "Software product assurance", "M", "Merged with the software development plan"),
    ("U", "ECSS-U-AS-10C Rev.1", "Space debris mitigation (ISO 24113)", "A",
     "Disposal within 5 years, passivation; drives MR-004"),
    ("X", "CDS Rev 14.1", "CubeSat Design Specification", "A",
     "Launch interface; mass line exceeded and handled by deviation (X-02)"),
]
cnt = Counter(s for *_, s, _ in MATRIX)
by_branch = Counter((b, s) for b, _, _, s, _ in MATRIX)

# ----------------------------------------------------------------------------- 3B
APP_H = [  # (SE id, NPR section, process, decision FC/T/NA, justification)
    ("SE-07", "3.2.2.1", "Stakeholder expectations definition", "FC", "One customer, one ConOps (O1)"),
    ("SE-08", "3.2.3.1", "Technical requirements definition", "FC", "Requirement set in YAML, ECSS-E-ST-10-06C rules"),
    ("SE-09", "3.2.4.1", "Logical decomposition", "T", "Function tree at system level only"),
    ("SE-10", "3.2.5.1", "Design solution definition", "FC", "Design definition file per review"),
    ("SE-11", "3.2.6.1", "Product implementation", "T", "Catalogue units bought; imager and harness made"),
    ("SE-12", "3.2.7.1", "Product integration", "T", "One integration flow on the protoflight model"),
    ("SE-13", "3.2.8.1", "Product verification", "T", "Protoflight; analysis in CI replaces some unit tests"),
    ("SE-14", "3.2.9.1", "Product validation", "T", "Operations validated on the simulator, not on a second model"),
    ("SE-15", "3.2.10.1", "Product transition", "FC", "Shipment and launch-site plan as written"),
    ("SE-16", "3.2.11.1", "Technical planning", "T", "SEMP merged into the project plan (NPR 7123.1D 6.2 allows it for small projects)"),
    ("SE-17", "3.2.12.1", "Requirements management", "FC", "Git, merge-request review, trace checks"),
    ("SE-18", "3.2.13.1", "Interface management", "T", "IRD and ICD combined per interface"),
    ("SE-19", "3.2.14.1", "Technical risk management", "FC", "5 x 5 register, monthly review"),
    ("SE-20", "3.2.15.1", "Configuration management", "T", "Git baselines; no separate CM organisation"),
    ("SE-21", "3.2.16.1", "Technical data management", "T", "Repository plus generated documents"),
    ("SE-22", "3.2.17.1", "Technical assessment", "T", "Reviews per X-07, TPMs per SEP"),
    ("SE-23", "3.2.18.1", "Decision analysis", "FC", "Trade-off reports to ECSS-E-ST-10C Annex L"),
]
hcnt = Counter(d for _, _, _, d, _ in APP_H)

# ----------------------------------------------------------------------------- Table A-1 at PDR
# (document, DRD, reviews marked) as read from ECSS-E-ST-10C Rev.1 Table A-1
A1 = [
    ("Mission description document", "E-ST-10 B", "MDR PRR"),
    ("Preliminary technical requirements specification", "E-ST-10-06 A", "MDR PRR"),
    ("Technical requirements specification", "E-ST-10-06 A", "SRR"),
    ("Interface requirements document", "E-ST-10-24 A", "PRR SRR PDR"),
    ("System engineering plan", "E-ST-10 D", "MDR PRR SRR PDR CDR QR AR"),
    ("Technology plan", "E-ST-10 E", "PRR SRR PDR"),
    ("Technology readiness status list", "E-ST-10 E", "MDR PRR SRR PDR"),
    ("Technology matrix", "E-ST-10 F", "PRR SRR PDR"),
    ("Verification plan", "E-ST-10-02 A", "PRR SRR PDR CDR QR AR"),
    ("AIT QM/FM plan", "E-ST-10-03 A", "PDR CDR QR AR"),
    ("Space debris mitigation plan", "U-AS-10", "MDR PRR SRR PDR CDR QR AR ORR FRR LRR ELR MCR"),
    ("Other related plans (E-ST-10 Annex D)", "E-ST-10 D", "PRR SRR PDR CDR QR AR"),
    ("Coordinate system document", "E-ST-10-09 A", "PRR SRR PDR CDR QR"),
    ("Design definition file", "E-ST-10 G", "PRR SRR PDR CDR QR"),
    ("Function tree", "E-ST-10 H", "PRR SRR PDR"),
    ("Product tree", "M-ST-10 B", "PRR SRR PDR"),
    ("Specification tree", "E-ST-10 J", "SRR PDR"),
    ("Technical budget", "E-ST-10 I", "PRR SRR PDR CDR QR AR"),
    ("Preliminary TS for next lower level", "E-ST-10-06 A", "PRR SRR"),
    ("TS for next lower level", "E-ST-10-06 A", "SRR PDR"),
    ("DDF for next lower level", "E-ST-10 G", "PDR CDR QR AR"),
    ("Interface control document", "E-ST-10-24 B", "SRR PDR CDR QR AR ORR FRR LRR"),
    ("Product user manual", "E-ST-10 P", "CDR QR AR ORR FRR LRR CRR ELR MCR"),
    ("Design justification file", "E-ST-10 K", "PRR SRR PDR CDR QR"),
    ("Requirements traceability matrix", "E-ST-10 N", "PRR SRR PDR"),
    ("Requirement justification file", "E-ST-10 O", "MDR PRR SRR PDR"),
    ("System concept report", "E-ST-10 C", "MDR PRR"),
    ("Trade-off reports", "E-ST-10 L", "MDR PRR SRR PDR CDR"),
    ("Verification control document", "E-ST-10-02 B", "PRR SRR PDR CDR QR AR ORR FRR LRR CRR ELR MCR"),
]
# EOSAT-1 combined document that carries each DRD at PDR
EOSAT_DOC = {
    "Interface requirements document": "D4 Interface control file (IRD+ICD per interface)",
    "Interface control document": "D4 Interface control file (IRD+ICD per interface)",
    "System engineering plan": "D1 Project plan (PM, SE, PA chapters)",
    "Other related plans (E-ST-10 Annex D)": "D1 Project plan (PM, SE, PA chapters)",
    "Space debris mitigation plan": "D1 Project plan (PM, SE, PA chapters)",
    "Technology plan": "D5 Technology and readiness file",
    "Technology readiness status list": "D5 Technology and readiness file",
    "Technology matrix": "D5 Technology and readiness file",
    "Verification plan": "D6 Verification and AIT plan",
    "AIT QM/FM plan": "D6 Verification and AIT plan",
    "Verification control document": "D2 Requirement baseline (YAML; TS, RTM, RJF, VCD generated)",
    "TS for next lower level": "D2 Requirement baseline (YAML; TS, RTM, RJF, VCD generated)",
    "Specification tree": "D2 Requirement baseline (YAML; TS, RTM, RJF, VCD generated)",
    "Requirements traceability matrix": "D2 Requirement baseline (YAML; TS, RTM, RJF, VCD generated)",
    "Requirement justification file": "D2 Requirement baseline (YAML; TS, RTM, RJF, VCD generated)",
    "Coordinate system document": "D3 Design definition and justification file",
    "Design definition file": "D3 Design definition and justification file",
    "DDF for next lower level": "D3 Design definition and justification file",
    "Function tree": "D3 Design definition and justification file",
    "Product tree": "D3 Design definition and justification file",
    "Design justification file": "D3 Design definition and justification file",
    "Trade-off reports": "D3 Design definition and justification file",
    "Technical budget": "D7 Budgets (generated margin report)",
}
at_pdr = [d for d, _, revs in A1 if "PDR" in revs.split()]
final_at_pdr = [d for d, _, revs in A1 if revs.split()[-1] == "PDR"]
missing = [d for d in at_pdr if d not in EOSAT_DOC]
assert not missing, missing
eos_docs = sorted(set(EOSAT_DOC[d] for d in at_pdr))


def dr22():
    """D2-DR-02: the SEP's delta-V margin rule decided whether the budget closed (former module, at PDR);
    on the iodine baseline both rules close."""
    import math
    live = yaml.safe_load(open(HERE.parents[2] / "sim/configs/eosat1/subsystems/prop.yaml", encoding="utf-8"))
    prop = _former_overlay(live)   # the finding as raised at PDR, on the former LMP-103S module (_former_prop.py)
    g0 = 9.80665
    md, mp, isp = prop["sc_dry_mass_kg"], prop["propellant_mass_kg"], FORMER_ISP_MEAN_S
    rho = prop["propellant_density_kg_m3"]; tank = prop["tank_volume_cm3"]
    cap = isp * g0 * math.log((md + mp) / md)
    calc = sum(FORMER_DV_LINES["calculated"].values()); maint = sum(FORMER_DV_LINES["orbit_maintenance"].values())
    pol = ext["eosat_policy"]
    eos = (calc + maint) * (1 + pol["phase_c_margin_pct"] / 100) * (1 + pol["ops_reserve_pct"] / 100)
    esa = calc * 1.05 + maint * 2.0
    print("\n" + "=" * 78 + "\nD2-DR-02  delta-V margin rule in the SEP\n" + "=" * 78)
    print(f"  capability {cap:.1f} m/s; EOSAT-1 rule requires {eos:.1f} (margin {cap - eos:+.1f});"
          f" ESA SRE-PA rule requires {esa:.1f} (margin {cap - esa:+.1f}) m/s")
    mp_esa = md * (math.exp(esa / (isp * g0)) - 1)
    print(f"  option 2: propellant for {esa:.1f} m/s = {mp_esa:.4f} kg (+{1000 * (mp_esa - mp):.0f} g),"
          f" volume {1e6 * mp_esa / rho:.0f} cm3 of the {tank:.0f} cm3 tank (now {1e6 * mp / rho:.0f} cm3);"
          f" wet mass {md + mp_esa:.2f} kg")
    ull = tank - 1e6 * mp_esa / rho
    print(f"           ullage {ull:.0f} cm3 -> end-of-blowdown pressure {prop['tank_pressure_bol_bar'] * ull / tank:.2f} bar"
          f" (now {prop['tank_pressure_eol_bar']} bar); arm interlock floor {prop['interlocks']['tank_p_min_bar']} bar")
    calc3 = calc - FORMER_DV_LINES["calculated"]["disposal_513_to_390"] + 30.1   # 405 km perigee, prop.yaml comment
    esa3 = calc3 * 1.05 + maint * 2.0
    print(f"  option 3: disposal to 405 km (30.1 m/s, 5.0 yr at solar minimum) -> ESA rule requires {esa3:.1f} m/s"
          f" (margin {cap - esa3:+.1f})")
    # what maintenance margin percentage closes the budget exactly under the ESA calculated-line rule
    k = (cap - calc * 1.05) / maint - 1
    print(f"  break-even margin on orbit-maintenance lines with 5 % on calculated lines: {100 * k:.0f} %")
    print(f"  check: ESA by hand {calc:.1f} x 1.05 + {maint:.1f} x 2 = {calc * 1.05:.2f} + {maint * 2:.1f} = {esa:.1f}")
    # after ECR-006: the iodine thruster (prop.yaml live)
    mpi, ispi = live["propellant_mass_kg"], live["isp_s"]
    capi = ispi * g0 * math.log((md + mpi) / md)
    ci = sum(ext["dv_lines"]["calculated"].values()); mi = sum(ext["dv_lines"]["orbit_maintenance"].values())
    eosi = (ci + mi) * (1 + pol["phase_c_margin_pct"] / 100) * (1 + pol["ops_reserve_pct"] / 100)
    esai = ci * 1.05 + mi * 2.0
    ki = (capi - ci * 1.05) / mi - 1
    print(f"  iodine baseline: capability {capi:.1f} m/s; EOSAT-1 rule {eosi:.2f} (margin {capi - eosi:+.1f});"
          f" ESA rule {ci:.2f} x 1.05 + {mi:.2f} x 2 = {esai:.2f} (margin {capi - esai:+.1f}) m/s;"
          f" break-even maintenance margin {100 * ki:.0f} %")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    print("=" * 78 + "\n3A  EOSAT-1 applicability matrix\n" + "=" * 78)
    print(f"  standards listed: {len(MATRIX)}; A {cnt['A']}, M {cnt['M']}, N {cnt['N']}")
    for b in "MEQUX":
        print(f"   branch {b}: " + ", ".join(f"{s} {by_branch[(b, s)]}" for s in "AMN"))
    print("\n" + "=" * 78 + "\n3B  NPR 7123.1D Appendix H, 17 common technical processes\n" + "=" * 78)
    assert len(APP_H) == 17 and [x[0] for x in APP_H] == [f"SE-{i:02d}" for i in range(7, 24)]
    print(f"  FC {hcnt['FC']}, T {hcnt['T']}, NA {hcnt['NA']}")
    print("\n" + "=" * 78 + "\n3C  SEP margin policy (d2_extensions.yaml, D1 Table 8.4, SRE-PA, GSFC)\n" + "=" * 78)
    mm, sm, gp = ext["maturity_margin_pct"], ext["system_margin_pct"], ext["gsfc_power_margin_pct"]
    print(f"  maturity margins A/B/C/D: {mm}; system mass margin by phase A/B/C/D: {sm}")
    print(f"  GSFC power margin vs EOL capability preA/A/B/C/D: {gp}; propellant residual {ext['propellant_residual_pct']} %")
    print(f"  compound allowance, all-D items in Phase A: {100 * (1.2 * 1.2 - 1):.0f} %;"
          f" all-A items in Phase C: {100 * (1.05 * 1.05 - 1):.2f} %")
    print("\n" + "=" * 78 + "\nECSS-E-ST-10C Rev.1 Table A-1: documents at PDR and the EOSAT-1 set\n" + "=" * 78)
    print(f"  rows in Table A-1 (excluding test/verification rows from CDR on): {len(A1)}")
    print(f"  documents expected at PDR: {len(at_pdr)}; finalised at PDR (last cross): {len(final_at_pdr)}")
    print(f"    finalised at PDR: {final_at_pdr}")
    print(f"  EOSAT-1 combined documents carrying them: {len(eos_docs)}")
    for d in eos_docs:
        print(f"    {d}: " + "; ".join(x for x in at_pdr if EOSAT_DOC[x] == d))
    print("\n" + "=" * 78 + "\nChapter 3 problem answers\n" + "=" * 78)
    eq_b = 0.101    # NUMBERS.md 1.4: EOSAT-1 equipment allowance at Phase A/B
    for ph, sysm_pct in (("A", 20), ("B", 10), ("C", 5)):
        print(f"  P3.7 total allowance over CBE, equipment {100 * eq_b:.1f} %, system {sysm_pct} %:"
              f" {100 * ((1 + eq_b) * (1 + sysm_pct / 100) - 1):.1f} % (Phase {ph})")
    dr22()
    if a.json:
        json.dump(dict(matrix_counts=cnt, app_h=hcnt, at_pdr=at_pdr, final_at_pdr=final_at_pdr,
                       eos_docs=eos_docs), open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
