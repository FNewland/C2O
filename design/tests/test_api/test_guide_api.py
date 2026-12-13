"""WP7 (winter 2027): guided-use state per study: the week the class is on, confirmed analysis
inputs (a person said "ours" or accepted the offered default), tasks closed by a role.
Invented people only."""
from __future__ import annotations

import pytest

INSTRUCTOR = "prof@c2o.live"


def iap(email: str, name: str, seat: str | None = None) -> dict:
    from urllib.parse import quote
    h = {"X-Goog-Authenticated-User-Email": f"accounts.google.com:{email}", "X-C2O-Name": quote(name)}
    if seat:
        h["X-C2O-Seat"] = seat
    return h


PROF = iap(INSTRUCTOR, "Prof")
ANA = iap("ana.t@c2o.live", "Ana Testperson")


@pytest.fixture(autouse=True)
def _env(monkeypatch, tmp_path):
    from spacecdf_server.seats import store
    monkeypatch.setenv("SPACECDF_INSTRUCTORS", INSTRUCTOR)
    monkeypatch.delenv("SMO_INSTRUCTORS", raising=False)
    monkeypatch.delenv("SPACECDF_REGISTRY_URL", raising=False)
    monkeypatch.delenv("SPACECDF_REGISTRY_FIXTURE", raising=False)
    monkeypatch.setenv("SPACECDF_DATA_DIR", str(tmp_path))
    store.reset_memory()
    yield
    store.reset_memory()


async def test_a_new_study_is_on_week_1_with_nothing_confirmed(client, study_obj, study):
    g = (await client.get(f"/api/guide/{study}", headers=ANA)).json()
    assert g["stage"]["week"] == 1 and g["stage"]["unlocked"] == []
    assert g["inputs"] == {} and g["done"] == {}


async def test_unknown_study_is_404(client):
    assert (await client.get("/api/guide/nope", headers=ANA)).status_code == 404
    assert (await client.get("/api/guide/..%2Fx", headers=ANA)).status_code == 404


async def test_only_the_instructor_sets_the_week_when_instructors_are_listed(client, study_obj, study):
    await client.post(f"/api/studies/{study}/team/preset", json={"team_size": "6"}, headers=PROF)
    r = await client.put(f"/api/guide/{study}/stage", json={"week": 3}, headers=ANA)
    assert r.status_code == 403 and r.json()["detail"]["code"] == "instructor_only"
    r = await client.put(f"/api/guide/{study}/stage", json={"week": 2, "unlocked": [1, 2, 4, 9]}, headers=PROF)
    assert r.status_code == 200, r.text
    st = r.json()["stage"]
    assert st["week"] == 2 and st["unlocked"] == [4] and st["by"] == "Prof"
    assert r.json()["can_set_stage"] is True
    assert (await client.get(f"/api/guide/{study}", headers=ANA)).json()["can_set_stage"] is False
    assert (await client.put(f"/api/guide/{study}/stage", json={"week": 6}, headers=PROF)).status_code == 422


async def test_a_customer_confirms_an_input_and_the_record_names_person_and_role(client, study_obj, study):
    await client.post(f"/api/studies/{study}/team/preset", json={"team_size": "6"}, headers=PROF)
    await client.post(f"/api/studies/{study}/team/roster", json={"people": [{"name": "Ana Testperson", "email": "ana.t@c2o.live"}]}, headers=PROF)
    # nobody in a role yet: refused
    r = await client.put(f"/api/guide/{study}/inputs/mission.lifetime", json={"state": "defined", "value": 3}, headers=ANA)
    assert r.status_code == 403 and r.json()["detail"]["code"] == "no_seat"
    r = await client.post(f"/api/studies/{study}/team/roles/assign-all", json={"role": "customer"}, headers=PROF)
    assert r.status_code == 200, r.text
    r = await client.put(f"/api/guide/{study}/inputs/mission.lifetime", json={"state": "defined", "value": 3, "label": "Design life"}, headers=ANA)
    assert r.status_code == 200, r.text
    rec = r.json()["inputs"]["mission.lifetime"]
    assert rec["state"] == "defined" and rec["value"] == 3 and rec["by"] == "Ana Testperson" and rec["role"] == "customer"
    r = await client.put(f"/api/guide/{study}/inputs/orbit.altitude", json={"state": "default_accepted", "value": 500}, headers=ANA)
    assert r.json()["inputs"]["orbit.altitude"]["state"] == "default_accepted"
    assert (await client.put(f"/api/guide/{study}/inputs/x", json={"state": "guessed"}, headers=ANA)).status_code == 422
    assert (await client.put(f"/api/guide/{study}/inputs/bad key", json={"state": "defined"}, headers=ANA)).status_code == 422
    r = await client.delete(f"/api/guide/{study}/inputs/mission.lifetime", headers=ANA)
    assert "mission.lifetime" not in r.json()["inputs"] and "orbit.altitude" in r.json()["inputs"]


async def test_a_role_closes_a_task_and_reopens_it(client, study_obj, study):
    # solo study (no roles): anyone may write
    r = await client.put(f"/api/guide/{study}/done/w2.needs.review", json={"role": "customer", "no_decision_reason": "nothing was changed"}, headers=ANA)
    assert r.status_code == 200, r.text
    d = r.json()["done"]["w2.needs.review"]
    assert d["by"] == "Ana Testperson" and d["role"] == "customer" and d["no_decision_reason"] == "nothing was changed"
    rev = r.json()["rev"]
    r = await client.delete(f"/api/guide/{study}/done/w2.needs.review", headers=ANA)
    assert r.json()["done"] == {} and r.json()["rev"] == rev + 1


async def test_state_survives_a_reload_from_disk(client, study_obj, study, tmp_path):
    await client.put(f"/api/guide/{study}/stage", json={"week": 4}, headers=PROF)
    from spacecdf_server.routers import guide
    assert (tmp_path / "guide" / f"{study}.json").exists()
    assert guide.load(study)["stage"]["week"] == 4


async def test_a_customer_writes_stakeholder_needs_and_mission_requirements_only(client, study_obj, study):
    """Week 2: everyone is Customer and enters the needs (level ``stakeholder``)."""
    await client.post(f"/api/studies/{study}/team/preset", json={"team_size": "6"}, headers=PROF)
    await client.post(f"/api/studies/{study}/team/roster", json={"people": [{"name": "Ana Testperson", "email": "ana.t@c2o.live"}]}, headers=PROF)
    await client.post(f"/api/studies/{study}/team/roles/assign-all", json={"role": "customer"}, headers=PROF)
    r = await client.post("/api/requirements/", json={"study_id": study, "level": "stakeholder", "code": "SN-T1",
                                                      "text": "Fire officers need detections each morning before 07:00"}, headers=ANA)
    assert r.status_code in (200, 201), r.text
    rid = r.json()["id"]
    r = await client.patch(f"/api/requirements/{rid}", json={"rationale": "90 % of mornings in the fire season"}, headers=ANA)
    assert r.status_code == 200, r.text
    r = await client.post("/api/requirements/", json={"study_id": study, "level": "system", "text": "x"}, headers=ANA)
    assert r.status_code == 403 and r.json()["detail"]["code"] == "customer_requirements_only"


async def test_week_4_coverage_an_open_element_needs_an_owner_and_a_date(client, study_obj, study):
    r = await client.put(f"/api/guide/{study}/parts/el1", json={"state": "sized"}, headers=ANA)
    assert r.status_code == 200 and r.json()["parts"]["el1"]["state"] == "sized"
    r = await client.put(f"/api/guide/{study}/parts/el2", json={"state": "open"}, headers=ANA)
    assert r.status_code == 422 and r.json()["detail"]["code"] == "owner_required"
    r = await client.put(f"/api/guide/{study}/parts/el2", json={"state": "open", "owner": "Bram"}, headers=ANA)
    assert r.status_code == 422 and r.json()["detail"]["code"] == "due_required"
    r = await client.put(f"/api/guide/{study}/parts/el2", json={"state": "open", "owner": "Bram", "due": "2027-02-08", "note": "waits for the link budget"}, headers=ANA)
    p = r.json()["parts"]["el2"]
    assert (p["state"], p["owner"], p["due"], p["by"]) == ("open", "Bram", "2027-02-08", "Ana Testperson")
    assert (await client.put(f"/api/guide/{study}/parts/el3", json={"state": "looked"}, headers=ANA)).status_code == 422
    r = await client.delete(f"/api/guide/{study}/parts/el1", headers=ANA)
    assert set(r.json()["parts"]) == {"el2"}


async def test_with_guided_on_the_server_refuses_a_run_before_its_inputs_are_defined(client, study_obj, study, monkeypatch):
    r = await client.post(f"/api/studies/{study}/analyses/vv/run", json={}, headers=ANA)
    assert r.status_code != 409                                  # off by default: scripts and older studies run as before
    monkeypatch.setenv("SPACECDF_GUIDED", "1")
    r = await client.post(f"/api/studies/{study}/analyses/vv/run", json={}, headers=ANA)
    assert r.status_code == 409 and r.json()["detail"]["code"] == "inputs_missing"
    assert r.json()["detail"]["missing"] == ["requirements.thresholds"]
    r = await client.post(f"/api/design/{study}/run", json={}, headers=ANA)
    assert r.status_code == 409 and "orbit" in r.json()["detail"]["missing"]
    await client.put(f"/api/guide/{study}/inputs/requirements.thresholds", json={"state": "defined", "value": 3}, headers=ANA)
    r = await client.post(f"/api/studies/{study}/analyses/vv/run", json={}, headers=ANA)
    assert r.status_code != 409, r.text


def test_the_server_gate_and_the_browser_gate_require_the_same_inputs():
    import json as _json, shutil, subprocess
    from pathlib import Path
    from spacecdf_server.routers import guide
    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")
    src = Path(__file__).resolve().parents[2] / "frontend" / "src" / "guide" / "gating.ts"
    code = f"import * as g from {_json.dumps(str(src))}; console.log(JSON.stringify(Object.fromEntries(Object.entries(g.ANALYSES).map(([k, v]) => [k, v.required]))))"
    out = subprocess.run([node, "--experimental-strip-types", "--no-warnings", "--input-type=module", "-e", code], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    assert _json.loads(out.stdout) == guide.REQUIRED_INPUTS
