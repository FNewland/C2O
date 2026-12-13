"""Verification planning (winter 2027): the pure rules of services/verification_entries.py and
services/campaigns.py, and the hand-off files read by tools/se_trace, tools/ait_kit and tools/mfg.
Invented requirements, shaped like the course example Northern Fire and Ice."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

from spacecdf_server.services import campaigns as cp
from spacecdf_server.services import verification_entries as vf
from spacecdf_server.services import verification_handoff as ho

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "tools"

REQS = [
    {"id": "SN-1", "code": "SN-1", "level": "stakeholder", "priority": 1, "text": "Communities need ice break-up maps"},
    {"id": "MR-1", "code": "MIS-DAT-04", "level": "mission", "req_type": "performance", "parent_id": "SN-1",
     "text": "Level-2 ice products shall reach each community within 48 h during break-up", "acceptance": "<= 48 h"},
    {"id": "SR-1", "code": "SEG-SS-02", "level": "system", "req_type": "performance", "parent_id": "MR-1",
     "text": "The spacecraft shall point the boresight to any target within 30 deg roll in 60 s"},
    {"id": "SS-1", "code": "ADC-PNT-01", "level": "subsystem", "req_type": "performance", "parent_id": "SR-1",
     "text": "The ADCS shall control the boresight to within 1.0 deg (3 sigma)", "threshold_param_path": "aocs.pointing_deg",
     "threshold_op": "<=", "threshold_value": "1.0"},
    {"id": "RG-1", "code": "REG-SPC-04", "level": "mission", "req_type": "regulatory",
     "text": "An ISED earth station licence shall be granted for each ground station 12 months before launch"},
    {"id": "SW-1", "code": "OBD-SW-01", "level": "system", "req_type": "functional", "parent_id": "MR-1",
     "text": "The on-board software shall run a stored plan for 48 h without ground contact"},
]


def E(i, rid, method, level, stage, role="aocs_engineer", **kw):
    return {"id": f"e{i}", "requirement_id": rid, "origin": "person", "method": method, "level": level, "stage": stage,
            "role": role, "status": kw.pop("status", "defined"), "activity": kw.pop("activity", "do it"),
            "acceptance_criterion": kw.pop("crit", "as stated"), **kw}


# ── offers ────────────────────────────────────────────────────────────────────

def test_offers_follow_type_and_level_and_never_come_as_entries():
    by = {r["id"]: r for r in REQS}
    assert [o["method"] for o in vf.offers(by["SN-1"])] == ["T", "R"] and vf.offers(by["SN-1"])[0]["stage"] == "in_orbit"
    assert [o["method"] for o in vf.offers(by["SS-1"])] == ["A", "T"]
    assert [o["method"] for o in vf.offers(by["RG-1"])] == ["R", "I"]
    sw = vf.offers(by["SW-1"])
    assert [o["test_kind"] for o in sw] == ["unit_test", "integration_test", "system_test"]
    rec = vf.offers({**by["SR-1"], "verification_methods": ["A", "D"], "verification_phase": "QR"})
    assert [(o["method"], o["source"], o["stage"]) for o in rec] == [("A", "record", "qualification"), ("T", "record", "qualification")]
    rows = vf.build_matrix(REQS, [])
    assert all(r["entries"] == [] and not r["complete"] and "none" in r["gaps"] for r in rows)


# ── gaps and roll-up ──────────────────────────────────────────────────────────

def test_gap_rules():
    es = [E(1, "SR-1", "T", "subsystem", "qualification", crit=""),
          E(2, "SS-1", "A", "subsystem", "development"),
          E(3, "RG-1", "R", "segment", "development", status="passed"),
          E(4, "MR-1", "T", "segment", "qualification", role=None),
          E(5, "SW-1", None, None, None, status="waived", waiver_reason="No measure in the text")]
    rows = {r["id"]: r for r in vf.build_matrix(REQS, es)}
    assert set(rows["SR-1"]["gaps"]) >= {"test_no_criterion", "below_level"}
    assert rows["RG-1"]["gaps"] == ["done_no_evidence"]
    assert "no_role" in rows["MR-1"]["gaps"]
    assert rows["SW-1"]["gaps"] == ["unverifiable"] and rows["SW-1"]["complete"] and rows["SW-1"]["verifiable"] is False
    assert "must_have_no_path" in rows["SN-1"]["gaps"]
    es.append(E(6, "SS-1", "T", "in_orbit", "in_orbit"))
    rows = {r["id"]: r for r in vf.build_matrix(REQS, es)}
    assert "must_have_no_path" not in rows["SN-1"]["gaps"]        # an in-orbit check under it
    assert rows["SR-1"]["rollup"]["children_verified"] == 1
    assert rows["MR-1"]["rollup"]["below_levels"] == ["subsystem", "in_orbit"]
    s = vf.summary(list(rows.values()))
    assert s["entries"] == 6 and s["by_method"]["T"] == 3 and s["gaps"]["none"] == 1   # SN-1 has none of its own


def test_a_generated_row_is_an_offer_and_a_person_entry_counts():
    gen = {"id": "g1", "requirement_id": "SS-1", "origin": "generated", "method": "A", "level": "subsystem", "phase": "PDR"}
    rows = {r["id"]: r for r in vf.build_matrix(REQS, [gen])}
    assert rows["SS-1"]["entries"] == [] and rows["SS-1"]["offers"][0]["source"] == "generated"
    legacy = {**gen, "origin": None}
    assert {r["id"]: r for r in vf.build_matrix(REQS, [legacy])}["SS-1"]["entries"] == []


def test_filters():
    es = [E(1, "SS-1", "A", "subsystem", "development"), E(2, "SR-1", "T", "spacecraft", "qualification", role="thermal_engineer")]
    rows = vf.build_matrix(REQS, es)
    assert [r["id"] for r in vf.filter_rows(rows, method="T")] == ["SR-1"]
    assert [r["id"] for r in vf.filter_rows(rows, role="thermal_engineer")] == ["SR-1"]
    assert [r["id"] for r in vf.filter_rows(rows, stage="development")] == ["SS-1"]
    assert "SS-1" not in [r["id"] for r in vf.filter_rows(rows, gaps_only=True)]


# ── campaigns ────────────────────────────────────────────────────────────────

def _entries():
    es = []
    n = 0
    for i, (what, model, role) in enumerate([("Random vibration, protoflight level", "PFM", "structures_engineer"),
                                              ("Sine vibration survey", "PFM", "aocs_engineer"),
                                              ("Thermal vacuum cycling", "PFM", "thermal_engineer"),
                                              ("Thermal vacuum cycling", "EM", "thermal_engineer"),
                                              ("End-to-end test through the ground station", "PFM", "comms_engineer"),
                                              ("RF compatibility with the ground station receiver", "PFM", "comms_engineer"),
                                              ("Full functional test", "PFM", "systems_engineer"),
                                              ("Deployment of the antennas", "PFM", "comms_engineer"),
                                              ("Mass properties and fit check", "PFM", "structures_engineer")]):
        n += 1
        es.append(E(n, "SR-1", "T", "spacecraft", "qualification", role=role, activity=what, item_model=model))
    es += [E(20, "SW-1", "T", "unit", "development", test_kind="unit_test", activity="Plan executor unit tests", role="comms_engineer"),
           E(21, "SW-1", "T", "spacecraft", "qualification", test_kind="integration_test", item_model="EM",
             activity="Stored plan on the flat-sat", role="comms_engineer"),
           E(22, "SS-1", "A", "subsystem", "development", phase="PDR"), E(23, "SR-1", "A", "spacecraft", "development"),
           E(24, "RG-1", "R", "segment", "development", role="team_leader"),
           E(25, "SR-1", "I", "spacecraft", "acceptance", item_model="PFM", activity="Workmanship inspection", role="systems_engineer"),
           E(26, "SS-1", "T", "in_orbit", "in_orbit", activity="Pointing against stars"),
           E(27, "MR-1", "T", "segment", "acceptance", item_model="PFM", activity="Thermal vacuum at acceptance level", role="thermal_engineer"),
           E(28, "SR-1", "T", "spacecraft", "qualification", status="waived", waiver_reason="similarity")]
    return es


def test_grouping_rules():
    groups = cp.propose_groups(_entries())
    by = {g["name"]: g for g in groups}
    assert sum(len(g["entry_ids"]) for g in groups) == len(_entries()) - 1           # the waived one is not planned
    vib = by["Vibration and shock, spacecraft (qualification, PFM)"]
    assert set(vib["entry_ids"]) == {"e1", "e2"} and vib["roles"] == ["aocs_engineer", "structures_engineer"]
    assert "Thermal vacuum, spacecraft (qualification, EM)" in by and "Thermal vacuum, spacecraft (qualification, PFM)" in by
    assert by["Thermal vacuum, system / segment (acceptance, PFM)"]["entry_ids"] == ["e27"]   # stage and level split
    assert "End-to-end with the ground segment, spacecraft (qualification, PFM)" in by
    assert set(by["Flat-sat software integration, spacecraft (qualification, EM)"]["entry_ids"]) == {"e21"}
    assert by["Flat-sat software integration, unit (development)"]["entry_ids"] == ["e20"]
    assert by["In-orbit commissioning"]["entry_ids"] == ["e26"]
    assert {g["family"] for g in groups} == {"test", "analysis", "review", "inspection"}
    assert by["Vibration and shock, spacecraft (qualification, PFM)"]["name_fr"].startswith("Vibrations et chocs")


def test_order_and_dependencies_follow_stage_level_and_the_v1_sequence():
    groups = cp.propose_groups(_entries())
    names = [g["name"] for g in groups]
    pos = {n: i for i, n in enumerate(names)}
    assert names[-1] == "In-orbit commissioning"
    assert pos["Flat-sat software integration, unit (development)"] < pos["Vibration and shock, spacecraft (qualification, PFM)"]
    seq = ["Functional test, spacecraft (qualification, PFM)", "Mass properties and fit check, spacecraft (qualification, PFM)",
           "Deployment, spacecraft (qualification, PFM)", "Vibration and shock, spacecraft (qualification, PFM)",
           "Thermal vacuum, spacecraft (qualification, PFM)", "RF compatibility and EMC, spacecraft (qualification, PFM)",
           "End-to-end with the ground segment, spacecraft (qualification, PFM)"]
    assert [pos[s] for s in seq] == sorted(pos[s] for s in seq)
    assert all(pos[g["name"]] < pos["Thermal vacuum, system / segment (acceptance, PFM)"] for g in groups
               if g["stage"] == "qualification")                                   # qualification before acceptance
    tv = next(g for g in groups if g["name"] == "Thermal vacuum, spacecraft (qualification, PFM)")
    vib = next(g for g in groups if g["name"].startswith("Vibration"))
    tv_em = next(g for g in groups if g["name"] == "Thermal vacuum, spacecraft (qualification, EM)")
    assert vib["group_key"] in tv["depends_on"]                       # same model: vibration, then thermal vacuum
    assert vib["group_key"] not in tv_em["depends_on"]                # the EM does not wait for the PFM
    tv_acc = next(g for g in groups if g["stage"] == "acceptance" and g["family"] == "test")
    assert tv_acc["depends_on"] and next(g for g in groups if g["group_key"] == tv_acc["depends_on"][0])["stage"] == "qualification"
    assert all(not g["depends_on"] for g in groups if g["family"] in ("analysis", "review"))


def test_agreement_needs_every_involved_role():
    c = {"owner_role": "systems_engineer", "agreements": {"thermal_engineer": {"by": "Bea"}}}
    st = cp.agreement_state(c, [{"role": "thermal_engineer"}, {"role": "structures_engineer"}])
    assert st["roles"] == ["structures_engineer", "systems_engineer", "thermal_engineer"] and st["shared"]
    assert st["missing"] == ["structures_engineer", "systems_engineer"] and not st["complete"]


def test_stage_problems_are_reported_never_fixed():
    cs = [{"id": "a", "order": 1, "family": "test", "stage": "acceptance", "level": "spacecraft"},
          {"id": "b", "order": 2, "family": "test", "stage": "qualification", "level": "spacecraft"},
          {"id": "c", "order": 3, "family": "test", "stage": "qualification", "level": "unit"}]
    codes = [(p["code"], p["first"], p["then"]) for p in cp.stage_problems(cs)]
    assert ("stage_order", "a", "b") in codes and ("level_order", "b", "c") in codes


# ── hand-offs: the tools accept what SpaceCDF writes ─────────────────────────

def _campaigns():
    es = _entries()
    out = []
    for i, g in enumerate(cp.propose_groups(es), start=1):
        out.append({**g, "id": f"c{i}", "code": f"VC-{i:02d}", "plan": {}, "agreement": {"agreed": [], "missing": g["roles"]}})
    ids = {g["group_key"]: g["id"] for g in out}
    for c in out:
        c["depends_on"] = [ids[k] for k in c["depends_on"]]
        for eid in c["entry_ids"]:
            next(e for e in es if e["id"] == eid)["campaign_id"] = c["id"]
    return out, es


def _tool(name: str):
    src = TOOLS / name / "src"
    if str(src) not in sys.path:
        sys.path.insert(0, str(src))


def test_se_trace_accepts_the_requirements_and_vcd(tmp_path):
    pytest.importorskip("yaml")
    _tool("se_trace")
    from c2o_se_trace import load_requirements, load_vcd, rollup, structure
    cs, es = _campaigns()
    rows = vf.build_matrix(REQS, es)
    files = ho.se_trace_files(rows, study_name="Northern Fire and Ice", role_label=lambda k: k)
    for k, v in files.items():
        (tmp_path / k).write_text(v, encoding="utf-8")
    reqs = load_requirements(tmp_path / "requirements.yaml")
    assert {r.id for r in reqs} == {"SN-1", "MIS-DAT-04", "SEG-SS-02", "ADC-PNT-01", "REG-SPC-04", "OBD-SW-01"}
    s = structure(reqs)
    assert not getattr(s, "errors", []), s.errors
    sr = next(r for r in reqs if r.id == "SEG-SS-02")
    assert sr.method == ["T", "A", "I"] and sr.parent == ["MIS-DAT-04"] and sr.closes_at == "AR"
    lines, header = load_vcd(tmp_path / "vcd.yaml")
    assert len(lines) == 5 and header["stages"][-1] == "CRR"            # SN-1 has no entry: no VCD line
    assert next(ln for ln in lines if ln.id == "ADC-PNT-01").closes_at == "CRR"        # in-orbit = IOV = CRR
    ru = rollup(lines)
    assert ru is not None


def test_ait_kit_accepts_the_procedure_skeleton_keys(tmp_path):
    _tool("ait_kit")
    from c2o_ait_kit import cases as ak
    from c2o_core import casefile
    cs, es = _campaigns()
    rows = vf.build_matrix(REQS, es)
    files = ho.ait_kit_skeletons(cs, es, rows, study_name="Northern Fire and Ice", role_label=lambda k: k)
    assert len(files) == sum(1 for c in cs if c["family"] == "test")
    for name, text in files.items():
        p = tmp_path / name
        p.write_text(text, encoding="utf-8")
        doc = casefile.load_case(p, "c2o.ait_kit.procedure/1", ak.PROC_KEYS | {"title", "note"})   # schema and keys
        assert doc["requirements"] and doc["card"].startswith("[TO BE CHOSEN")


def test_mfg_runs_the_ait_schedule(tmp_path):
    _tool("mfg")
    from c2o_mfg.cases import run_schedule
    cs, _ = _campaigns()
    cs[0]["plan"] = {"duration_wd": 4}
    p = tmp_path / "ait_schedule.yaml"
    p.write_text(ho.mfg_schedule(cs, study_name="Northern Fire and Ice"), encoding="utf-8")
    res = run_schedule(p)
    assert res.passed, [c.detail for c in res.checks]
    assert res.data["duration"] > 0 and len(res.data["activities"]) == len(cs)


def test_draft_model_marks_the_draft_and_lists_gaps():
    cs, es = _campaigns()
    rows = vf.build_matrix(REQS, es)
    for c in cs:
        c["agreement"] = cp.agreement_state(c, [e for e in es if e.get("campaign_id") == c["id"]])
    for lang, word in (("en", "DRAFT FOR THE TEAM TO REVIEW"), ("fr", "ÉBAUCHE À REVOIR PAR L’ÉQUIPE")):
        doc = cp.draft_model(study_name="NFI", campaigns=cs, entries=es, rows=rows, plan={}, role_label=lambda k: k, lang=lang)
        md = cp.to_markdown(doc)
        assert word in md and md.count("### ") == len(cs) and "flowchart LR" in md
        assert ("No open gaps." not in md) and ("SN-1" in md)                   # SN-1 has no entry of its own
        assert cp.to_pdf(doc)[:4] == b"%PDF"


def test_a_long_test_flow_runs_over_pages():
    """75 campaigns (the Northern Fire and Ice plan) give 19 rows of boxes: the flow is drawn in
    parts that fit a page, where one drawing taller than the frame failed the whole PDF."""
    cs, es = _campaigns()
    rows = vf.build_matrix(REQS, es)
    base = cs[0]
    many = [{**base, "id": f"c{i:02d}", "code": f"TC-{i:02d}", "name": f"Campaign {i}", "name_fr": f"Campagne {i}",
             "depends_on": [f"c{i - 1:02d}"] if i else [], "agreement": {"roles": [], "agreed": [], "complete": False}}
            for i in range(75)]
    for lang in ("en", "fr"):
        doc = cp.draft_model(study_name="NFI", campaigns=many, entries=es, rows=rows, plan={}, role_label=lambda k: k,
                             lang=lang)
        assert cp.to_pdf(doc)[:4] == b"%PDF"


def test_units_are_tested_before_the_spacecraft_and_qualification_before_acceptance():
    es = [E(1, "SR-1", "T", "spacecraft", "qualification", activity="Random vibration", item_model="PFM"),
          E(2, "SS-1", "T", "unit", "acceptance", activity="Star tracker acceptance test", item_model="PFM"),
          E(3, "SR-1", "T", "spacecraft", "acceptance", activity="Final functional test", item_model="PFM"),
          E(4, "SS-1", "T", "unit", "qualification", activity="Star tracker qualification", item_model="QM")]
    names = [g["name"] for g in cp.propose_groups(es)]
    assert names == ["Functional test, unit (qualification, QM)", "Functional test, unit (acceptance, PFM)",
                     "Vibration and shock, spacecraft (qualification, PFM)", "Functional test, spacecraft (acceptance, PFM)"]
    assert cp.reason_text(cp.group_key(es[1]), 1, ["aocs_engineer"], "en") == "1 test at unit level, stage acceptance, on the PFM."


def test_a_must_have_mission_requirement_needs_a_path_too():
    """Owner ruling, 11 Dec 2026: the same rule as for stakeholder needs."""
    reqs = [{**r, "priority": 1} if r["id"] == "MR-1" else r for r in REQS]
    es = [E(1, "MR-1", "A", "segment", "development")]
    row = {r["id"]: r for r in vf.build_matrix(reqs, es)}["MR-1"]
    assert "must_have_no_path" in row["gaps"]
    es.append(E(2, "SR-1", "T", "spacecraft", "acceptance"))
    assert "must_have_no_path" not in {r["id"]: r for r in vf.build_matrix(reqs, es)}["MR-1"]["gaps"]
    assert "must_have_no_path" not in {r["id"]: r for r in vf.build_matrix(REQS, es[:1])}["MR-1"]["gaps"]   # priority 2: no rule
