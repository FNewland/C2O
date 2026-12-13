"""WP6 (winter 2027): proposals written by a person, comments, review with a reason; the
create-mission choices as one source of truth logged as decisions; level scoping of proposals and
issues; the decision log and its weekly export (PDF, JSON, CSV). Invented people only."""
from __future__ import annotations

import json
from urllib.parse import quote

import pytest

from tests.test_api.conftest import make_element

INSTRUCTOR = "prof@c2o.live"


def iap(email: str, name: str | None = None, seat: str | None = None) -> dict:
    h = {"X-Goog-Authenticated-User-Email": f"accounts.google.com:{email}"}
    if name:
        h["X-C2O-Name"] = quote(name)
    if seat:
        h["X-C2O-Seat"] = seat
    return h


PROF = iap(INSTRUCTOR, "Prof")
ANA = iap("ana.t@c2o.live", "Ana Testperson")            # Power + Thermal
BRAM = iap("bram.t@c2o.live", "Bram Testperson")         # Power + Thermal
CHLOE = iap("chloe.t@c2o.live", "Chloé Testperson")      # Mission analysis
DEV = iap("dev.t@c2o.live", "Dev Testperson")            # Team leader + Systems
EVA = iap("eva.t@c2o.live", "Eva Testperson")            # Comms


@pytest.fixture(autouse=True)
def _seat_env(monkeypatch):
    from spacecdf_server.seats import store
    monkeypatch.setenv("SPACECDF_INSTRUCTORS", INSTRUCTOR)
    monkeypatch.delenv("SMO_INSTRUCTORS", raising=False)
    monkeypatch.delenv("SPACECDF_REGISTRY_URL", raising=False)
    monkeypatch.delenv("SPACECDF_REGISTRY_FIXTURE", raising=False)
    store.reset_memory()
    yield
    store.reset_memory()


async def team(client, study):
    r = await client.post(f"/api/studies/{study}/team/preset", json={"team_size": "6"}, headers=PROF)
    assert r.status_code == 200, r.text
    for role, people in (("power_engineer+thermal_engineer", ["ana.t", "bram.t"]), ("mission_analyst", ["chloe.t"]),
                         ("team_leader+systems_engineer", ["dev.t"]), ("comms_engineer", ["eva.t"])):
        r = await client.post(f"/api/studies/{study}/team/roles/assign", headers=PROF, json={
            "role": role, "people": [{"name": p.split(".")[0].title() + " Testperson", "email": f"{p}@c2o.live"} for p in people]})
        assert r.status_code == 200, r.text


async def tree(client, study):
    root = await make_element(client, study, "Mission", "mission")
    sc = await make_element(client, study, "Spacecraft", "system", parent_id=root["id"])
    eps = await make_element(client, study, "EPS", "subsystem", parent_id=sc["id"], subsystem_domain="power")
    obc = await make_element(client, study, "OBC", "subsystem", parent_id=sc["id"], subsystem_domain="obdh")
    return root, sc, eps, obc


async def test_mission_choices_catalogue_has_three_choices_with_material(client):
    r = await client.get("/api/mission-choices")
    assert r.status_code == 200
    ch = {c["key"]: c for c in r.json()["choices"]}
    assert set(ch) == {"spacecraft_class", "orbit_type", "launch_option"}
    for c in ch.values():
        assert c["explain"]["en"] and c["explain"]["fr"] and c["affects"]["fr"]
        assert c["book"][0]["url"]["en"].startswith("https://") and c["videos"]
        assert c["change_later"]["fr"]
    assert ch["orbit_type"]["videos"][0]["url"]["en"].endswith("/videos/v-des-05/")
    assert {x["key"] for x in r.json()["later"]} >= {"payload", "link"}


async def test_create_mission_logs_the_three_choices_and_they_change_later(client, study_obj, study):
    # creation through the API with the three choices
    r = await client.post("/api/studies/", headers=CHLOE, json={
        "requirements": {"name": "Arctic test", "spacecraft_class": "nano", "launch_option": "rideshare_sso",
                         "orbit": {"orbit_type": "sso", "altitude_km": 500, "inclination_deg": 97.4}},
        "team_size": "6", "choice_rationale": {"orbit_type": "Same light at each pass for the imager"}})
    assert r.status_code == 200, r.text
    sid = r.json()["id"]
    st = (await client.get(f"/api/studies/{sid}", headers=CHLOE)).json()["requirements"]
    assert st["launch_option"] == "rideshare_sso" and st["launch_vehicle"].startswith("Rideshare to SSO")
    log = (await client.get(f"/api/studies/{sid}/team/decisions?scope=me", headers=CHLOE)).json()["entries"]
    assert {e["data"]["key"] for e in log if e["kind"] == "mission_choice"} == {"spacecraft_class", "orbit_type", "launch_option"}
    orbit = next(e for e in log if e["data"].get("key") == "orbit_type")
    assert orbit["rationale"] == "Same light at each pass for the imager" and orbit["level"] == "mission"
    # the creator owns the session; Chloé joins mission analysis and changes the orbit type later
    r = await client.post(f"/api/studies/{sid}/team/roles/assign", headers=PROF,
                          json={"role": "mission_analyst", "person_ids": ["iap:chloe.t@c2o.live"]})
    assert r.status_code == 200, r.text
    r = await client.post(f"/api/studies/{sid}/mission/choice", headers=iap("chloe.t@c2o.live", "Chloé Testperson", "mission_analyst"),
                          json={"key": "orbit_type", "value": "leo", "rationale": "ISS release is cheaper"})
    assert r.status_code == 200, r.text
    assert r.json()["choices"]["orbit_type"] == "leo"
    assert any("does not usually reach" in w for w in r.json()["warnings"])     # rideshare_sso → LEO
    st = (await client.get(f"/api/studies/{sid}", headers=CHLOE)).json()["requirements"]["orbit"]
    assert st["orbit_type"] == "leo" and st["inclination_deg"] == 51.6 and st["altitude_km"] == 420
    # the orbit trade's Apply (PATCH /mission) is logged too
    r = await client.patch(f"/api/studies/{sid}/mission", headers=iap("chloe.t@c2o.live", "Chloé Testperson", "mission_analyst"),
                           json={"orbit": {"orbit_type": "sso", "altitude_km": 550, "auto_inclination": True}})
    assert r.status_code == 200, r.text
    ch = (await client.get(f"/api/studies/{sid}/mission/choices", headers=CHLOE)).json()
    assert ch["values"]["orbit_type"] == "sso" and ch["last_change"]["orbit_type"]["by"] == "Chloé Testperson"
    # another role cannot change it directly: it writes a proposal instead
    r = await client.post(f"/api/studies/{sid}/team/roles/assign", headers=PROF,
                          json={"role": "comms_engineer", "person_ids": [], "people": [{"name": "Eva Testperson", "email": "eva.t@c2o.live"}]})
    r = await client.post(f"/api/studies/{sid}/mission/choice", headers=iap("eva.t@c2o.live", "Eva Testperson", "comms_engineer"),
                          json={"key": "orbit_type", "value": "leo"})
    assert r.status_code == 409 and r.json()["detail"]["code"] == "owned_by_other_seat"


async def test_a_person_proposes_others_comment_owner_decides_with_reason(client, study_obj, study):
    _, _, eps, obc = await tree(client, study)
    await team(client, study)
    # Eva (Comms) proposes a change to a Power parameter, asking Thermal and Systems to comment
    r = await client.post(f"/api/studies/{study}/team/proposals", headers=iap("eva.t@c2o.live", "Eva Testperson", "comms_engineer"), json={
        "target_type": "parameter", "target": {"element_id": eps["id"], "field": "power_avg_w", "value": 14.0},
        "title": "Raise the EPS power allowance", "rationale": "The radio draws 6 W in transmit; 10 W is too tight.",
        "evidence": [{"label": "Link budget", "value": "6 W TX", "url": "https://example.org/linkbudget"}],
        "affected_roles": ["power_engineer+thermal_engineer", "team_leader+systems_engineer"]})
    assert r.status_code == 201, r.text
    p = r.json()
    assert p["owner_seat"] == "power_engineer" and p["level"] == "subsystem" and p["source"] == "proposal"
    assert "thermal_engineer" in p["affected_seats"]
    # nothing changed yet
    assert (await client.get(f"/api/elements/{eps['id']}", headers=PROF)).json().get("power_avg_w") != 14.0
    # Bram (Power+Thermal, affected) comments; Chloé (not affected) may not
    r = await client.post(f"/api/studies/{study}/team/proposals/{p['id']}/comments", headers=BRAM, json={"text": "Fine if the battery holds in eclipse"})
    assert r.status_code == 200 and r.json()["comments"][0]["name"] == "Bram Testperson"
    r = await client.post(f"/api/studies/{study}/team/proposals/{p['id']}/comments", headers=CHLOE, json={"text": "hm"})
    assert r.status_code == 403
    # Eva cannot decide her own proposal; Ana (owning role) accepts with a reason
    r = await client.post(f"/api/studies/{study}/team/proposals/{p['id']}/decide", headers=EVA, json={"decision": "accept", "reason": "fine by me"})
    assert r.status_code == 403
    r = await client.post(f"/api/studies/{study}/team/proposals/{p['id']}/decide", headers=ANA, json={"decision": "accept"})
    assert r.status_code == 422          # the reason is required
    r = await client.post(f"/api/studies/{study}/team/proposals/{p['id']}/decide", headers=ANA,
                          json={"decision": "accept", "reason": "Battery margin stays above 20 % in eclipse"})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "accepted"
    assert (await client.get(f"/api/elements/{eps['id']}", headers=PROF)).json()["power_avg_w"] == 14.0
    # both land in the decision log: Eva's proposal, Ana's review
    team_log = (await client.get(f"/api/studies/{study}/team/decisions?scope=team", headers=ANA)).json()["entries"]
    kinds = {(e["kind"], e["person_name"]) for e in team_log}
    assert ("proposal", "Eva Testperson") in kinds and ("review", "Ana Testperson") in kinds
    review = next(e for e in team_log if e["kind"] == "review")
    assert review["rationale"].startswith("Battery margin") and review["seat_id"] == "power_engineer"


async def test_requirement_and_choice_proposals_and_systems_may_decide(client, study_obj, study):
    root, *_ = await tree(client, study)
    await team(client, study)
    r = await client.post("/api/requirements/", headers=PROF, json={"study_id": study, "element_id": root["id"], "level": "mission",
                                                                    "text": "The mission shall image the Arctic weekly", "code": "MIS-01"})
    rid = r.json()["id"]
    r = await client.post(f"/api/studies/{study}/team/proposals", headers=iap("chloe.t@c2o.live", "Chloé Testperson", "mission_analyst"), json={
        "target_type": "requirement", "target": {"requirement_id": rid, "changes": {"text": "The mission shall image the Arctic every 3 days"}},
        "title": "Revisit every 3 days", "rationale": "The fire season needs it"})
    assert r.status_code == 201, r.text
    assert r.json()["owner_seat"] == "team_leader" and r.json()["level"] == "mission"
    r = await client.post(f"/api/studies/{study}/team/proposals/{r.json()['id']}/decide", headers=DEV,
                          json={"decision": "accept", "reason": "Agreed with the customer"})
    assert r.status_code == 200, r.text
    assert (await client.get(f"/api/requirements/{rid}", headers=PROF)).json()["text"].endswith("every 3 days")
    # a choice proposal from Comms, rejected by Systems with a reason
    r = await client.post(f"/api/studies/{study}/team/proposals", headers=iap("eva.t@c2o.live", "Eva Testperson", "comms_engineer"), json={
        "target_type": "choice", "target": {"key": "launch_option", "value": "dedicated_small"},
        "title": "Own launcher", "rationale": "Our own orbit"})
    pid = r.json()["id"]
    assert r.json()["owner_seat"] == "mission_analyst"
    r = await client.post(f"/api/studies/{study}/team/proposals/{pid}/decide", headers=DEV,
                          json={"decision": "reject", "reason": "Ten times the budget"})
    assert r.status_code == 200 and r.json()["status"] == "rejected"
    # level filter: mission-level proposals only
    r = await client.get(f"/api/studies/{study}/team/proposals?status=all&level=mission", headers=DEV)
    assert {p["target_type"] for p in r.json()["proposals"]} == {"requirement", "choice"}
    r = await client.get(f"/api/studies/{study}/team/proposals?status=all&level=subsystem", headers=DEV)
    assert r.json()["count"] == 0


async def test_issues_carry_a_level_filter_and_raise(client, study_obj, study):
    await tree(client, study)
    await team(client, study)
    await client.put(f"/api/studies/{study}/team/level", json={"level": "subsystem"}, headers=PROF)
    ana = iap("ana.t@c2o.live", "Ana Testperson", "power_engineer")
    r = await client.post(f"/api/studies/{study}/open-items", headers=ana, json={"title": "Battery too small for eclipse", "kind": "action"})
    assert r.status_code == 200, r.text
    item = r.json()
    assert item["level"] == "subsystem" and item["owner_seat"] == "power_engineer" and item["raised_by"] == "Ana Testperson"
    r = await client.post(f"/api/studies/{study}/open-items", headers=PROF, json={"title": "Mission budget", "kind": "decision", "level": "mission", "owner_seat": "team_leader"})
    r = await client.get(f"/api/studies/{study}/open-items?level=current", headers=ana)
    assert [i["title"] for i in r.json()["items"]] == ["Battery too small for eclipse"]
    r = await client.get(f"/api/studies/{study}/open-items?level=subsystem&level_mode=upto", headers=ana)
    assert len(r.json()["items"]) == 2
    r = await client.get(f"/api/studies/{study}/open-items?role=mine", headers=ana)
    assert {i["title"] for i in r.json()["items"]} == {"Battery too small for eclipse"}
    r = await client.post(f"/api/studies/{study}/open-items/{item['id']}/raise", headers=ana, json={"reason": "Needs a system trade"})
    assert r.status_code == 200, r.text
    up = r.json()
    assert up["level"] == "system" and up["owner_seat"] == "systems_engineer"
    assert up["data"]["raised"][0]["from"] == "subsystem" and up["data"]["previous_owner"] == "power_engineer"


async def test_decision_log_export_pdf_json_csv_and_file_name(client, study_obj, study, monkeypatch):
    await tree(client, study)
    await team(client, study)
    h = iap("ana.t@c2o.live", "Ana Testperson", "power_engineer")
    r = await client.post(f"/api/studies/{study}/team/decisions", headers=h, json={
        "subject": "Battery chemistry", "choice": "Li-ion 18650, 4 cells",
        "alternatives": [{"name": "Li-ion 18650", "chosen": True}, {"name": "LiPo pouch"}],
        "rationale": "Flight heritage and a 25 % margin in eclipse — ΔV unaffected",
        "links": [{"label": "Power budget", "where": "budget"}], "ai_use": "Asked an assistant to check the energy sum"})
    assert r.status_code == 201, r.text
    eid = r.json()["id"]
    assert r.json()["level"] == "mission"         # the team's level in work
    # the author edits the AI note; someone else may not
    assert (await client.patch(f"/api/studies/{study}/team/decisions/{eid}", headers=BRAM, json={"ai_use": "x"})).status_code == 403
    r = await client.patch(f"/api/studies/{study}/team/decisions/{eid}", headers=h, json={"ai_use": "None"})
    assert r.json()["ai_use"] == "None"
    r = await client.get(f"/api/studies/{study}/team/decisions/export?format=json&from=2026-01-01&to=2030-12-31", headers=h)
    assert r.status_code == 200
    data = json.loads(r.text)
    assert data["schema"] == "c2o.decision-log/1" and data["entries"][0]["person_name"] == "Ana Testperson"
    assert data["entries"][0]["seat_id"] == "power_engineer"
    r = await client.get(f"/api/studies/{study}/team/decisions/export?format=csv&from=2026-01-01&to=2030-12-31", headers=h)
    assert "Li-ion 18650 *" in r.text and "Power" in r.text
    r = await client.get(f"/api/studies/{study}/team/decisions/export?format=pdf&from=2027-01-18&to=2027-01-21&lang=fr", headers=h)
    assert r.status_code == 200 and r.content.startswith(b"%PDF")
    assert 'filename="ON27_W02_DL_Testperson_Ana.pdf"' in r.headers["content-disposition"]
    # another person's log: instructor only
    assert (await client.get(f"/api/studies/{study}/team/decisions?scope=person&person=iap:ana.t@c2o.live", headers=BRAM)).status_code == 403
    r = await client.get(f"/api/studies/{study}/team/decisions?scope=person&person=iap:ana.t@c2o.live&from=2026-01-01&to=2030-12-31", headers=PROF)
    assert r.json()["count"] == 0          # a personal record stays private, even to the instructor
    # the role's log: Bram shares the role
    r = await client.get(f"/api/studies/{study}/team/decisions/export?scope=role&role=power_engineer&format=json&from=2026-01-01&to=2030-12-31", headers=BRAM)
    assert r.status_code == 200 and len(json.loads(r.text)["entries"]) == 0          # not in the role view either
    assert "_DL_" in r.headers["content-disposition"]
    assert (await client.get(f"/api/studies/{study}/team/decisions?scope=role&role=power_engineer", headers=EVA)).status_code == 403


async def test_logbook_decision_is_mirrored_and_survives_the_purge(client, study_obj, study, tmp_path, monkeypatch):
    monkeypatch.setenv("SMO_LOGBOOK_DIR", str(tmp_path))
    import sys
    import spacecdf_server.logbook.router  # noqa: F401
    from spacecdf_server.logbook.store import LogbookStore
    lb_router = sys.modules["spacecdf_server.logbook.router"]
    monkeypatch.setattr(lb_router, "store", LogbookStore(tmp_path))
    await tree(client, study)
    await team(client, study)
    h = iap("ana.t@c2o.live", "Ana Testperson", "power_engineer")
    r = await client.post("/api/logbook/entries", headers=h, json={
        "kind": "decision", "text": "-", "tool": "design", "lang": "en",
        "context": {"study_id": study, "tab": "budget", "level": 3},
        "record": {"v": 1, "decision_id": "D-3.2-POWER", "subject": "Solar array", "choice": "Two deployable 6U wings",
                   "rationale": "Eclipse 35 %", "options": [{"name": "Body-mounted"}, {"name": "Deployable", "chosen": True}]}})
    assert r.status_code == 201, r.text
    log = (await client.get(f"/api/studies/{study}/team/decisions?scope=me&from=2026-01-01&to=2030-12-31", headers=h)).json()["entries"]
    m = next(e for e in log if e["source_ref"].startswith("logbook:"))
    assert m["choice"] == "Two deployable 6U wings" and m["level"] == "subsystem" and m["seat_id"] == "power_engineer"
    # the private logbook purges; the study log keeps the decision
    lb_router.store.delete_all("ana.t@c2o.live")
    log = (await client.get(f"/api/studies/{study}/team/decisions?scope=me&from=2026-01-01&to=2030-12-31", headers=h)).json()["entries"]
    assert any(e["source_ref"].startswith("logbook:") for e in log)


def test_week_numbers_follow_the_course_calendar():
    from datetime import date
    from spacecdf_server.seats import decision_log as dl
    assert dl.week_of(date(2027, 1, 14)) == 1
    assert dl.week_of(date(2027, 1, 18)) == 2
    assert dl.week_of(date(2027, 2, 17)) == 5          # reading week counts with week 5
    assert dl.week_of(date(2027, 2, 25)) == 6
    assert dl.week_of(date(2026, 12, 1)) is None
    assert dl.file_name(scope="person", week=3, fmt="pdf", family="Núñez", given="José Luis") == "ON27_W03_DL_Nunez_Jose-Luis.pdf"


async def test_counter_proposal_goes_back_to_the_author_role(client, study_obj, study):
    _, _, eps, _ = await tree(client, study)
    await team(client, study)
    eva = iap("eva.t@c2o.live", "Eva Testperson", "comms_engineer")
    r = await client.post(f"/api/studies/{study}/team/proposals", headers=eva, json={
        "target_type": "parameter", "target": {"element_id": eps["id"], "field": "power_avg_w", "value": 16.0},
        "title": "More power for the radio", "rationale": "Transmit at 6 W"})
    pid = r.json()["id"]
    r = await client.post(f"/api/studies/{study}/team/proposals/{pid}/decide", headers=ANA,
                          json={"decision": "counter", "reason": "12 W keeps the eclipse margin", "counter": {"value": 12.0}})
    assert r.status_code == 200, r.text
    out = r.json()
    assert out["status"] == "countered" and out["counter"]["owner_seat"] == "comms_engineer"
    assert out["counter"]["new"]["power_avg_w"] == 12.0
    # Eva's role accepts the counter; the value is applied
    r = await client.post(f"/api/studies/{study}/team/proposals/{out['counter']['id']}/decide", headers=eva,
                          json={"decision": "accept", "reason": "12 W is enough at 2 W TX duty"})
    assert r.status_code == 200, r.text
    assert (await client.get(f"/api/elements/{eps['id']}", headers=PROF)).json()["power_avg_w"] == 12.0


async def test_needs_carry_measure_and_must_have(client, study_obj, study):
    await team(client, study)
    await client.post(f"/api/studies/{study}/team/roles/assign-all", headers=PROF, json={"role": "customer"})
    cust = iap("ana.t@c2o.live", "Ana Testperson", "customer")
    r = await client.post("/api/requirements/", headers=cust, json={
        "study_id": study, "level": "stakeholder", "text": "Fire crews need a hot-spot map each morning",
        "measure": "map delivered by 07:00 local, 90 % of days", "must_have": True})
    assert r.status_code in (200, 201), r.text
    rid = r.json()["id"]
    got = (await client.get(f"/api/requirements/{rid}", headers=PROF)).json()
    assert got["acceptance"].startswith("map delivered") and got["priority"] == 1


async def test_prepared_role_plan_applies_at_its_time(client, study_obj, study):
    await team(client, study)
    await client.post(f"/api/studies/{study}/team/roles/assign-all", headers=PROF, json={"role": "customer"})
    r = await client.post(f"/api/studies/{study}/team/roles/plans", headers=PROF, json={
        "name": "Week 2, 19:20", "apply_at": "2020-01-18T19:20:00-05:00",
        "assignments": {"customer": [], "payload_lead": ["iap:ana.t@c2o.live", "iap:bram.t@c2o.live"]}})
    assert r.status_code == 201, r.text
    t = (await client.get(f"/api/studies/{study}/team", headers=ANA)).json()      # the next read applies it
    assert next(x for x in t["roles"] if x["key"] == "customer")["count"] == 0
    assert t["me"]["active"] == "payload_lead"
    plans = (await client.get(f"/api/studies/{study}/team/roles/plans", headers=PROF)).json()["plans"]
    assert plans[0]["applied_at"]


async def test_review_snapshot_is_read_only(client, study_obj, study):
    root, *_ = await tree(client, study)
    await team(client, study)
    r = await client.post(f"/api/studies/{study}/team/snapshots", headers=PROF, json={"label": "PDR"})
    assert r.status_code == 201, r.text
    snap = r.json()["study_id"]
    assert snap != study and "PDR" in r.json()["name"]
    els = (await client.get(f"/api/studies/{snap}/elements", headers=PROF)).json()
    assert {e["name"] for e in els} >= {"Mission", "EPS"}
    e = next(x for x in els if x["name"] == "EPS")
    r = await client.patch(f"/api/elements/{e['id']}", headers=PROF, json={"version": e["version"], "mass_kg": 9})
    assert r.status_code == 423 and r.json()["detail"]["code"] == "snapshot_read_only"
    r = await client.post(f"/api/studies/{study}/team/snapshots", headers=PROF, json={"label": "PDR", "at": "2027-02-22T17:30:00-05:00"})
    assert r.status_code == 201 and r.json()["study_id"] is None


async def test_logbook_export_range_header_and_course_hold(client, study_obj, study, tmp_path, monkeypatch):
    import sys
    from datetime import datetime, timedelta, timezone
    import spacecdf_server.logbook.router  # noqa: F401
    from spacecdf_server.logbook.store import LogbookStore
    lb_router = sys.modules["spacecdf_server.logbook.router"]
    st = LogbookStore(tmp_path)
    monkeypatch.setattr(lb_router, "store", st)
    await team(client, study)
    h = iap("ana.t@c2o.live", "Ana Testperson", "power_engineer")
    await client.post("/api/logbook/entries", headers=h, json={"kind": "thought", "text": "Eclipse is long", "tool": "design",
                                                                 "context": {"study_id": study}})
    r = await client.get(f"/api/logbook/export?format=html&study_id={study}&from=2026-01-01&to=2030-12-31", headers=h)
    assert r.status_code == 200, r.text
    assert "Ana Testperson" in r.text and "Power" in r.text and "API test study" in r.text
    assert 'filename="ON27_W12_DL_Testperson_Ana.html"' in r.headers["content-disposition"]
    r = await client.get(f"/api/logbook/export?format=json&study_id={study}&from=2020-01-01&to=2020-01-02", headers=h)
    assert json.loads(r.text)["entries"] == []
    # course hold: nothing is purged before the date; after it the 48-hour rule applies again
    later = datetime.now(timezone.utc) + timedelta(days=30)
    monkeypatch.setenv("SMO_LOGBOOK_KEEP_UNTIL", "2099-05-14")
    assert st.purge(now=later)["deleted"] == 0
    monkeypatch.setenv("SMO_LOGBOOK_KEEP_UNTIL", "2020-05-14")
    assert st.purge(now=later)["deleted"] == 1
