"""API audit 2026-12-14: the seat write guard sees the study of rows named only by their own id.

Before, ``PATCH /api/functions/{id}`` (and function ports, exchanges, realizations, exchange
items, relations, options, conflicts, verification items and entries, test campaigns) named no
study, so the guard let the write through: a person with no seat, an Observer, a frozen study or
a review snapshot could change or delete those rows. And ``?study_id=`` won over the element in
the path, so naming one's own study in the query opened an element of another study.
Fixture people only (``*.example``).
"""
from __future__ import annotations

import pytest

PROF = {"X-Goog-Authenticated-User-Email": "accounts.google.com:prof@school.example", "X-C2O-Name": "Prof"}


def iap(email: str, name: str = "Student") -> dict:
    return {"X-Goog-Authenticated-User-Email": f"accounts.google.com:{email}", "X-C2O-Name": name}


P_A = iap("a.power@school.example", "Ana")       # holds power in study A only
P_B = iap("b.lead@school.example", "Ben")        # team leader of study B
OBS = iap("b.obs@school.example", "Oli")         # observer in study B


@pytest.fixture(autouse=True)
def _seat_env(monkeypatch):
    from spacecdf_server.seats import store
    from spacecdf_server.seats.instructor import invalidate_gate_cache
    monkeypatch.setenv("SPACECDF_INSTRUCTORS", "prof@school.example")
    monkeypatch.delenv("SMO_INSTRUCTORS", raising=False)
    store.reset_memory()
    invalidate_gate_cache()
    yield
    store.reset_memory()


@pytest.fixture()
async def two_studies(client, db_factory):
    from spacecdf_common.models.study import Study
    from spacecdf_server.db.models import StudyRow
    from spacecdf_server.routers.studies import get_study_store
    async with db_factory() as s:
        s.add(StudyRow(id="study-A", name="A", meta_json={}))
        s.add(StudyRow(id="study-B", name="B", meta_json={}))
        await s.commit()
    for sid in ("study-A", "study-B"):
        get_study_store()[sid] = Study(id=sid, name=sid)
        r = await client.post(f"/api/studies/{sid}/team/preset", json={"team_size": "9"}, headers=PROF)
        assert r.status_code == 200, r.text
    assert (await client.post("/api/studies/study-A/team/claim", json={"seats": ["power_engineer"]}, headers=P_A)).status_code == 200
    assert (await client.post("/api/studies/study-B/team/claim", json={"seats": ["team_leader"]}, headers=P_B)).status_code == 200
    assert (await client.post("/api/studies/study-B/team/claim", json={"seats": ["observer"]}, headers=OBS)).status_code == 200
    return "study-A", "study-B"


async def _function(client, sid: str, headers: dict) -> dict:
    r = await client.post(f"/api/functions/?study_id={sid}", json={"name": "Provide power"}, headers=headers)
    assert r.status_code == 200, r.text
    return r.json()


async def test_function_of_another_study_is_refused(client, two_studies):
    _, b = two_studies
    fn = await _function(client, b, P_B)
    r = await client.patch(f"/api/functions/{fn['id']}", json={"version": fn["version"], "name": "x"}, headers=P_A)
    assert r.status_code == 403 and r.json()["detail"]["code"] == "no_seat"
    r = await client.delete(f"/api/functions/{fn['id']}", headers=P_A)
    assert r.status_code == 403
    # naming one's own study in the query does not open the other study's row
    r = await client.patch(f"/api/functions/{fn['id']}?study_id=study-A", json={"version": fn["version"], "name": "x"},
                           headers=P_A)
    assert r.status_code == 403
    r = await client.patch(f"/api/functions/{fn['id']}", json={"version": fn["version"], "name": "Own team"}, headers=P_B)
    assert r.status_code == 200, r.text


async def test_observer_and_frozen_study_refuse_function_writes(client, two_studies):
    _, b = two_studies
    fn = await _function(client, b, P_B)
    r = await client.patch(f"/api/functions/{fn['id']}", json={"version": fn["version"], "name": "x"}, headers=OBS)
    assert r.status_code == 403 and r.json()["detail"]["code"] == "observer_read_only"
    assert (await client.post(f"/api/instructor/studies/{b}/freeze", json={"frozen": True}, headers=PROF)).status_code == 200
    r = await client.delete(f"/api/functions/{fn['id']}", headers=P_B)
    assert r.status_code == 423 and r.json()["detail"]["code"] == "study_frozen"


async def test_element_path_wins_over_query_study(client, two_studies):
    _, b = two_studies
    r = await client.post(f"/api/elements/?study_id={b}", json={"name": "EPS", "element_type": "subsystem",
                                                                  "subsystem_domain": "power"}, headers=PROF)
    assert r.status_code == 200, r.text
    el = r.json()
    r = await client.patch(f"/api/elements/{el['id']}?study_id=study-A", json={"version": el["version"], "name": "x"},
                           headers=P_A)
    assert r.status_code == 403, r.text


async def test_unknown_row_id_still_reaches_the_route(client, two_studies):
    r = await client.patch("/api/functions/no-such-function", json={"version": 1, "name": "x"}, headers=P_A)
    assert r.status_code == 404


async def test_decision_records_respect_snapshot_freeze_and_observer(client, two_studies):
    """The team routes are outside the guard; a decision record was accepted on a review
    snapshot, in a frozen study and from an Observer."""
    _, b = two_studies
    body = {"subject": "Orbit", "choice": "SSO 550 km", "rationale": "Meets the revisit time."}
    assert (await client.post(f"/api/studies/{b}/team/decisions", json=body, headers=P_B)).status_code == 201
    r = await client.post(f"/api/studies/{b}/team/decisions", json=body, headers=OBS)
    assert r.status_code == 403 and r.json()["detail"]["code"] == "observer_read_only"
    snap = await client.post(f"/api/studies/{b}/team/snapshots", json={"label": "PDR"}, headers=PROF)
    assert snap.status_code == 201, snap.text
    sid = snap.json()["study_id"]
    r = await client.post(f"/api/studies/{sid}/team/decisions", json=body, headers=P_B)
    assert r.status_code == 423 and r.json()["detail"]["code"] == "snapshot_read_only"
    assert (await client.post(f"/api/instructor/studies/{b}/freeze", json={"frozen": True}, headers=PROF)).status_code == 200
    r = await client.post(f"/api/studies/{b}/team/decisions", json=body, headers=P_B)
    assert r.status_code == 423 and r.json()["detail"]["code"] == "study_frozen"
