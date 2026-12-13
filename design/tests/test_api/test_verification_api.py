"""Verification planning on every requirement and the test plan builder (winter 2027,
docs/plan_2027-01/SPACECDF_VERIFICATION.md). Invented people only."""
from __future__ import annotations

import csv
import io
import zipfile

import pytest

from tests.test_api.conftest import make_requirement

INSTRUCTOR = "prof@c2o.live"


def iap(email: str, name: str, seat: str | None = None) -> dict:
    from urllib.parse import quote
    h = {"X-Goog-Authenticated-User-Email": f"accounts.google.com:{email}", "X-C2O-Name": quote(name)}
    if seat:
        h["X-C2O-Seat"] = seat
    return h


ANA = iap("ana.t@c2o.live", "Ana Testperson")


@pytest.fixture(autouse=True)
def _env(monkeypatch, tmp_path):
    from spacecdf_server.seats import store
    monkeypatch.setenv("SPACECDF_INSTRUCTORS", INSTRUCTOR)
    monkeypatch.delenv("SPACECDF_REGISTRY_URL", raising=False)
    monkeypatch.delenv("SPACECDF_REGISTRY_FIXTURE", raising=False)
    monkeypatch.setenv("SPACECDF_DATA_DIR", str(tmp_path))
    store.reset_memory()
    yield
    store.reset_memory()


async def _reqs(client, study):
    await make_requirement(client, study, "SN-1", level="stakeholder", priority=1,
                           text="Fire agencies need burn-scar maps within a day of a clear overpass")
    await make_requirement(client, study, "MR-1", level="mission", parent_id="SN-1", req_type="performance",
                           text="The mission shall deliver burn-scar maps within 24 h of acquisition")
    await make_requirement(client, study, "SR-AOCS-1", level="system", parent_id="MR-1", req_type="performance",
                           text="The spacecraft shall point the payload boresight within 1.0 deg (3 sigma)")
    await make_requirement(client, study, "SS-AOCS-1", level="subsystem", parent_id="SR-AOCS-1", req_type="performance",
                           text="The ADCS shall estimate attitude to within 0.2 deg (3 sigma)")


async def _add(client, rid, headers=ANA, **body):
    r = await client.post(f"/api/requirements/{rid}/verification", json=body, headers=headers)
    assert r.status_code == 201, r.text
    return r.json()


async def test_offer_is_not_an_entry_and_accepting_it_is_logged(client, study_obj, study):
    await _reqs(client, study)
    row = (await client.get("/api/requirements/SR-AOCS-1/verification")).json()
    assert row["entries"] == [] and row["offers"], "a starting suggestion is offered"
    assert "none" in row["gaps"] and "offer_open" in row["gaps"] and not row["complete"]
    offer = row["offers"][0]
    assert offer["method"] == "A" and offer["source"] == "rules"            # a number on the design: analysis first
    out = await _add(client, "SR-AOCS-1", method=offer["method"], level=offer["level"], stage=offer["stage"], offer=offer,
                     activity="Pointing budget from the ADCS simulation", acceptance_criterion="<= 1.0 deg 3 sigma",
                     role="aocs_engineer")
    e = out["entry"]
    assert e["origin"] == "person" and e["decided_by"] == "Ana Testperson" and e["status"] == "defined"
    assert out["row"]["complete"] and out["row"]["offers"] == []
    log = (await client.get(f"/api/studies/{study}/team/decisions?scope=me", headers=ANA)).json()
    assert any(x["kind"] == "verification" and "Accepted the starting suggestion" in x["choice"] for x in log["entries"])


async def test_several_entries_roll_up_to_the_parent(client, study_obj, study):
    await _reqs(client, study)
    await _add(client, "SS-AOCS-1", method="A", level="subsystem", stage="development", activity="Estimator covariance",
               acceptance_criterion="<= 0.2 deg", role="aocs_engineer")
    await _add(client, "SR-AOCS-1", method="A", level="subsystem", stage="development", activity="Pointing budget",
               acceptance_criterion="<= 1 deg", role="aocs_engineer")
    row = (await client.get("/api/requirements/SR-AOCS-1/verification")).json()
    assert "below_level" in row["gaps"]                    # a spacecraft requirement checked only at subsystem level
    await _add(client, "SR-AOCS-1", method="T", level="spacecraft", stage="qualification", item_model="EM",
               activity="Closed-loop test on the flat-sat with the star tracker stimulator", role="aocs_engineer")
    out = await _add(client, "SR-AOCS-1", method="T", level="in_orbit", stage="in_orbit",
                     activity="Pointing check against stars in commissioning", acceptance_criterion="<= 1 deg 3 sigma",
                     role="mission_analyst")
    row = out["row"]
    assert len(row["entries"]) == 3 and "below_level" not in row["gaps"]
    assert "test_no_criterion" in row["gaps"]              # the flat-sat test has no success criterion yet
    assert row["rollup"]["children_total"] == 1 and row["rollup"]["children_verified"] == 1
    assert row["rollup"]["below_levels"] == ["subsystem"]
    parent = (await client.get("/api/requirements/MR-1/verification")).json()
    assert set(parent["rollup"]["below_levels"]) == {"subsystem", "spacecraft", "in_orbit"}


async def test_must_have_need_needs_a_path_to_acceptance_or_orbit(client, study_obj, study):
    await _reqs(client, study)
    await _add(client, "SN-1", method="R", level="segment", stage="development", activity="Review of the flow-down",
               acceptance_criterion="every clause covered", role="customer")
    row = (await client.get("/api/requirements/SN-1/verification")).json()
    assert "must_have_no_path" in row["gaps"]
    await _add(client, "SS-AOCS-1", method="T", level="unit", stage="acceptance", activity="Star tracker acceptance test",
               acceptance_criterion="noise <= 10 arcsec", role="aocs_engineer")
    row = (await client.get("/api/requirements/SN-1/verification")).json()
    assert "must_have_no_path" not in row["gaps"]          # a path reaches acceptance through the flow-down


async def test_not_verifiable_is_a_requirement_problem_and_the_smart_check_says_so(client, study_obj, study):
    await make_requirement(client, study, "SR-X", level="system", text="The spacecraft shall be robust", rationale="r",
                           parent_id=None)
    r = await client.post("/api/requirements/SR-X/verification/none", json={"reason": "No measure: what counts as robust?"},
                          headers=ANA)
    assert r.status_code == 201, r.text
    row = r.json()["row"]
    assert row["complete"] and "unverifiable" in row["gaps"] and row["verifiable"] is False
    smart = (await client.get(f"/api/requirements/verify?study_id={study}")).json()
    issue = next(i for i in smart["issues"] if i.get("requirement_id") == "SR-X" or i.get("code") == "SR-X")
    assert "verifiable" in issue["codes"]


async def test_status_rules_and_waiver(client, study_obj, study):
    await _reqs(client, study)
    e = (await _add(client, "MR-1", method="A", level="segment", stage="development", role="systems_engineer"))["entry"]
    assert e["status"] == "planned"                        # what and criterion missing
    r = await client.patch(f"/api/verification-entries/{e['id']}", json={"status": "passed"}, headers=ANA)
    assert r.status_code == 422 and r.json()["detail"]["code"] == "evidence_required"
    r = await client.patch(f"/api/verification-entries/{e['id']}", json={"status": "waived"}, headers=ANA)
    assert r.status_code == 422 and r.json()["detail"]["code"] == "reason_required"
    r = await client.patch(f"/api/verification-entries/{e['id']}", json={"activity": "Data-flow analysis",
                                                                        "acceptance_criterion": "<= 24 h"}, headers=ANA)
    assert r.json()["entry"]["status"] == "defined"
    r = await client.patch(f"/api/verification-entries/{e['id']}", json={"status": "passed", "evidence_ref": "analysis:run-1"},
                           headers=ANA)
    assert r.json()["entry"]["status"] == "passed"
    assert (await client.post("/api/requirements/MR-1/verification", json={"level": "unit"}, headers=ANA)).status_code == 422


async def test_generated_rows_are_offers_and_never_replace_a_person(client, study_obj, study):
    await make_requirement(client, study, "SR-P", level="system", text="EPS mass <= 5 kg", threshold_param_path="power.mass_kg",
                           threshold_op="<=", threshold_value="5")
    await client.post(f"/api/studies/{study}/analyses/vv/run")
    row = (await client.get("/api/requirements/SR-P/verification")).json()
    assert row["entries"] == [] and row["offers"][0]["source"] == "generated" and not row["complete"]
    await _add(client, "SR-P", method="I", level="spacecraft", stage="acceptance", activity="Weigh the flight model",
               acceptance_criterion="<= 5 kg", role="power_engineer")
    await client.post(f"/api/studies/{study}/analyses/vv/run")
    row = (await client.get("/api/requirements/SR-P/verification")).json()
    assert [e["method"] for e in row["entries"]] == ["I"] and row["offers"] == []


async def _many(client, study):
    """24 entries across roles, levels, stages and models (the walk's test plan)."""
    await _reqs(client, study)
    specs = [
        ("SS-AOCS-1", "A", "subsystem", "development", "", "Estimator analysis", "aocs_engineer", ""),
        ("SS-AOCS-1", "T", "unit", "acceptance", "PFM", "Star tracker acceptance test", "aocs_engineer", ""),
        ("SR-AOCS-1", "T", "spacecraft", "qualification", "EM", "Closed-loop pointing on the flat-sat", "aocs_engineer", "integration_test"),
        ("SR-AOCS-1", "T", "in_orbit", "in_orbit", "", "Pointing check in commissioning", "mission_analyst", ""),
        ("MR-1", "T", "segment", "qualification", "EM", "End-to-end test with the ground station", "comms_engineer", ""),
        ("MR-1", "A", "segment", "development", "", "Data latency analysis", "mission_analyst", ""),
    ]
    for i in range(1, 7):
        await make_requirement(client, study, f"SR-T{i}", level="system", parent_id="MR-1", req_type="performance",
                               text=f"The spacecraft shall survive case {i}")
        specs += [(f"SR-T{i}", "T", "spacecraft", "qualification", "PFM", "Random vibration, 3 axes, protoflight level", "structures_engineer", ""),
                  (f"SR-T{i}", "T", "spacecraft", "qualification", "PFM", "Thermal vacuum cycling, 4 cycles", "thermal_engineer", ""),
                  (f"SR-T{i}", "A", "spacecraft", "development", "", "Thermal model analysis", "thermal_engineer", "")][: (3 if i <= 2 else 2 if i <= 4 else 1)]
    specs += [("SR-T1", "T", "spacecraft", "qualification", "PFM", "RF compatibility and EMC self-compatibility", "comms_engineer", ""),
              ("SR-T2", "T", "spacecraft", "acceptance", "PFM", "Mass properties and CDS fit check", "structures_engineer", ""),
              ("SR-T3", "T", "spacecraft", "qualification", "EM", "Flight software system test on the flat-sat", "comms_engineer", "system_test"),
              ("SR-T4", "R", "spacecraft", "development", "", "Design review of the deployment inhibits", "structures_engineer", ""),
              ("SR-T5", "I", "spacecraft", "acceptance", "PFM", "Inspection of labels and workmanship", "systems_engineer", "")]
    for rid, m, lv, st, model, what, role, tk in specs:
        await _add(client, rid, method=m, level=lv, stage=st, item_model=model, activity=what, role=role,
                   acceptance_criterion="as the requirement states", test_kind=tk or None)
    return len(specs)


async def test_test_plan_proposal_groups_orders_and_needs_every_role(client, study_obj, study):
    n = await _many(client, study)
    assert n >= 20
    tp = (await client.post(f"/api/studies/{study}/test-plan/propose", headers=ANA)).json()
    cs = tp["campaigns"]
    assert tp["summary"]["unassigned"] == 0 and sum(len(c["entry_ids"]) for c in cs) == n
    names = [c["name"] for c in cs]
    assert any(nm.startswith("Vibration and shock") for nm in names) and any(nm.startswith("Thermal vacuum") for nm in names)
    assert any(nm.startswith("In-orbit commissioning") for nm in names)
    assert any(nm.startswith("Flat-sat software integration") for nm in names)
    order = [c["stage"] for c in cs]
    assert order.index("in_orbit") == len(order) - 1                     # commissioning last
    vib = next(c for c in cs if c["name"].startswith("Vibration"))
    tv = next(c for c in cs if c["name"].startswith("Thermal vacuum"))
    assert cs.index(vib) < cs.index(tv) and vib["id"] in tv["depends_on"]   # V1 §4.2: vibration before thermal vacuum
    # a campaign shared by roles: agreed only when each has agreed
    shared = next(c for c in cs if c["agreement"]["shared"])
    roles = shared["agreement"]["roles"]
    for ro in roles[:-1]:
        tp = (await client.post(f"/api/test-plan/campaigns/{shared['id']}/agree", json={"role": ro}, headers=ANA)).json()
    c = next(x for x in tp["campaigns"] if x["id"] == shared["id"])
    assert not c["agreement"]["complete"] and c["agreement"]["missing"] == roles[-1:]
    tp = (await client.post(f"/api/test-plan/campaigns/{shared['id']}/agree", json={"role": roles[-1]}, headers=ANA)).json()
    assert next(x for x in tp["campaigns"] if x["id"] == shared["id"])["agreement"]["complete"]
    # any change asks again
    tp = (await client.patch(f"/api/test-plan/campaigns/{shared['id']}", json={"plan": {"risks": "Shaker booking"}},
                             headers=ANA)).json()
    assert next(x for x in tp["campaigns"] if x["id"] == shared["id"])["agreement"]["agreed"] == []


async def test_edit_split_merge_reorder_and_philosophy(client, study_obj, study):
    await _many(client, study)
    tp = (await client.post(f"/api/studies/{study}/test-plan/propose", headers=ANA)).json()
    vib = next(c for c in tp["campaigns"] if c["name"].startswith("Vibration"))
    tp = (await client.post(f"/api/test-plan/campaigns/{vib['id']}/split", json={"entry_ids": vib["entry_ids"][:2],
                                                                                "name": "Vibration, X axis first"},
                            headers=ANA)).json()
    new = next(c for c in tp["campaigns"] if c["name"] == "Vibration, X axis first")
    assert len(new["entry_ids"]) == 2 and vib["id"] in new["depends_on"]
    tp = (await client.post(f"/api/studies/{study}/test-plan/merge", json={"ids": [vib["id"], new["id"]],
                                                                          "name": "Vibration (all axes)"}, headers=ANA)).json()
    merged = next(c for c in tp["campaigns"] if c["id"] == vib["id"])
    assert merged["name"] == "Vibration (all axes)" and len(merged["entry_ids"]) == len(vib["entry_ids"])
    assert not any(c["id"] == new["id"] for c in tp["campaigns"])
    ids = [c["id"] for c in tp["campaigns"]]
    last = ids[-1]
    tp = (await client.put(f"/api/studies/{study}/test-plan/order", json={"ids": [last] + ids[:-1]}, headers=ANA)).json()
    assert tp["campaigns"][0]["id"] == last and tp["problems"]                 # commissioning first: the tool says so
    r = await client.put(f"/api/studies/{study}/test-plan/philosophy", json={"philosophy": "protoflight"}, headers=ANA)
    assert r.status_code == 422
    tp = (await client.put(f"/api/studies/{study}/test-plan/philosophy",
                           json={"philosophy": "protoflight", "rationale": "One flight model fits the budget"}, headers=ANA)).json()
    assert tp["plan"]["philosophy"] == "protoflight" and tp["plan"]["decided_by"] == "Ana Testperson"
    # re-proposing keeps the team's campaigns
    tp2 = (await client.post(f"/api/studies/{study}/test-plan/propose", headers=ANA)).json()
    assert any(c["name"] == "Vibration (all axes)" for c in tp2["campaigns"])


async def test_matrix_filters_exports_and_draft(client, study_obj, study):
    n = await _many(client, study)
    await client.post(f"/api/studies/{study}/test-plan/propose", headers=ANA)
    m = (await client.get(f"/api/studies/{study}/verification/matrix")).json()
    assert m["summary"]["entries"] == n and m["total"] == len(m["rows"])
    only_t = (await client.get(f"/api/studies/{study}/verification/matrix?method=T&stage=qualification")).json()
    assert only_t["rows"] and all(any(e["method"] == "T" and e["stage"] == "qualification" for e in r["entries"])
                                  for r in only_t["rows"])
    by_role = (await client.get(f"/api/studies/{study}/verification/matrix?role=thermal_engineer")).json()
    assert by_role["rows"] and len(by_role["rows"]) < m["total"]
    r = await client.get(f"/api/studies/{study}/verification/export?fmt=csv&lang=fr")
    rows = list(csv.reader(io.StringIO(r.content.decode("utf-8-sig"))))
    assert rows[0][0] == "Code" and rows[0][9] == "Ce qui sera fait" and len(rows) > n
    pdf = (await client.get(f"/api/studies/{study}/verification/export?fmt=pdf")).content
    assert pdf[:4] == b"%PDF"
    z = zipfile.ZipFile(io.BytesIO((await client.get(f"/api/studies/{study}/verification/export?fmt=se_trace")).content))
    assert sorted(z.namelist()) == ["se_trace/requirements.yaml", "se_trace/vcd.yaml"]
    md = (await client.get(f"/api/studies/{study}/test-plan/draft?fmt=md&lang=fr")).text
    assert "ÉBAUCHE À REVOIR PAR L’ÉQUIPE" in md and "```mermaid" in md and "Correspondance exigences-essais" in md
    md_en = (await client.get(f"/api/studies/{study}/test-plan/draft?fmt=md")).text
    assert "DRAFT FOR THE TEAM TO REVIEW" in md_en and "Model philosophy" in md_en and "Not decided yet" in md_en
    pdf = (await client.get(f"/api/studies/{study}/test-plan/draft?fmt=pdf&lang=fr")).content
    assert pdf[:4] == b"%PDF"
    s = (await client.get(f"/api/studies/{study}/verification/summary")).json()
    assert s["summary"]["in_campaign"] == n and s["campaigns"] >= 6


async def test_roles_only_in_a_study_with_roles(client, study_obj, study):
    prof = iap(INSTRUCTOR, "Prof")
    await make_requirement(client, study, "SR-1", level="system", text="The spacecraft shall do it")
    await client.post(f"/api/studies/{study}/team/preset", json={"team_size": "6"}, headers=prof)
    r = await client.post("/api/requirements/SR-1/verification", json={"method": "A"}, headers=iap("x@c2o.live", "Nobody"))
    assert r.status_code == 403 and r.json()["detail"]["code"] in ("no_role", "no_seat")


async def test_the_pdr_pack_carries_the_matrix_and_the_draft_plan(client, study_obj, study):
    await _many(client, study)
    await client.post(f"/api/studies/{study}/test-plan/propose", headers=ANA)
    r = await client.post(f"/api/exports/docs/{study}?review=pdr&fmt=zip&lang=en&crosscheck=false")
    assert r.status_code == 200, r.text[:400]
    z = zipfile.ZipFile(io.BytesIO(r.content))
    names = z.namelist()
    for f in ("documents/Verification_matrix.pdf", "data/verification_matrix.csv", "documents/Test_plan_DRAFT.pdf",
              "documents/Test_plan_DRAFT.md"):
        assert any(n.endswith(f) for n in names), (f, names)
    md = z.read(next(n for n in names if n.endswith("Test_plan_DRAFT.md"))).decode("utf-8")
    assert "DRAFT FOR THE TEAM TO REVIEW" in md


async def test_the_requirement_record_follows_the_decided_entries(client, study_obj, study):
    """The gate checklist, the VP document and the older VCD read the record's method fields."""
    await _reqs(client, study)
    a = (await _add(client, "SR-AOCS-1", method="A", level="subsystem", stage="development", role="aocs_engineer"))["entry"]
    t = (await _add(client, "SR-AOCS-1", method="T", level="in_orbit", stage="in_orbit", role="mission_analyst"))["entry"]
    rec = (await client.get("/api/requirements/SR-AOCS-1")).json()
    assert rec["verification_methods"] == ["T", "A"] and rec["verification_level"] == "mission" and rec["verification_phase"] == "IOV"
    await client.delete(f"/api/verification-entries/{t['id']}", headers=ANA)
    rec = (await client.get("/api/requirements/SR-AOCS-1")).json()
    assert rec["verification_methods"] == ["A"] and rec["verification_phase"] == "CDR"
    await client.delete(f"/api/verification-entries/{a['id']}", headers=ANA)
    rec = (await client.get("/api/requirements/SR-AOCS-1")).json()
    assert not rec.get("verification_method") and not rec.get("verification_methods")


async def test_the_pdr_checklist_reads_the_matrix_and_the_philosophy(client, study_obj, study):
    """Owner ruling, 11 Dec 2026: two must-pass lines in the PDR checklist."""
    await _reqs(client, study)

    async def crit():
        r = await client.get(f"/api/studies/{study}/rules/gates/pdr")
        assert r.status_code == 200, r.text
        body = r.json()
        items = body.get("criteria") or body.get("items") or []
        return {c["id"]: c for c in items}

    c = await crit()
    assert c["PDR-EC-09"]["status"] == "fail" and c["PDR-EC-09"]["priority"] == "must_pass"
    assert "SN-1" in c["PDR-EC-09"]["evidence_found"]
    assert c["PDR-EC-10"]["status"] == "fail"
    for rid, m, lv, st in (("SN-1", "T", "in_orbit", "in_orbit"), ("MR-1", "A", "segment", "development"),
                           ("SR-AOCS-1", "T", "spacecraft", "qualification"), ("SS-AOCS-1", "A", "subsystem", "development")):
        await _add(client, rid, method=m, level=lv, stage=st, activity="x", acceptance_criterion="y", role="aocs_engineer")
    await client.put(f"/api/studies/{study}/test-plan/philosophy",
                     json={"philosophy": "protoflight", "rationale": "One flight model"}, headers=ANA)
    c = await crit()
    assert c["PDR-EC-09"]["status"] == "pass", c["PDR-EC-09"]
    assert c["PDR-EC-10"]["status"] == "pass" and "Ana Testperson" in c["PDR-EC-10"]["evidence_found"]
