"""WP6 (winter 2027): roles in the room separate from people.

The team size fixes the number of roles; any number of people per role; one person in several
roles; everyone in one role in one action; attribution to the person with the role beside it;
the stand-alone owner; migration of version-1 team documents; the level in work.
Invented people only.
"""
from __future__ import annotations

import pytest

from tests.test_api.conftest import make_element

INSTRUCTOR = "prof@c2o.live"

# 26 invented people (no real student data)
GIVEN = ["Ana", "Bram", "Chloé", "Dev", "Eitan", "Fatou", "Gus", "Hana", "Ines", "Jules", "Kofi", "Léa", "Milo",
         "Nadia", "Omar", "Priya", "Quinn", "Rosa", "Sami", "Tariq", "Uma", "Victor", "Wen", "Xavier", "Yara", "Zoé"]
CLASS = [{"name": f"{g} Testperson", "email": f"{g.lower().replace('é', 'e').replace('ï', 'i')}.t@c2o.live"} for g in GIVEN]


def iap(email: str, name: str | None = None, seat: str | None = None, confirm: bool = False) -> dict:
    h = {"X-Goog-Authenticated-User-Email": f"accounts.google.com:{email}"}
    if name:
        from urllib.parse import quote
        h["X-C2O-Name"] = quote(name)
    if seat:
        h["X-C2O-Seat"] = seat
    if confirm:
        h["X-C2O-Confirm-Review"] = "1"
    return h


PROF = iap(INSTRUCTOR, "Prof")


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


async def six_roles(client, study):
    r = await client.post(f"/api/studies/{study}/team/preset", json={"team_size": "6"}, headers=PROF)
    assert r.status_code == 200, r.text
    return r.json()


async def class_of_26(client, study):
    r = await client.post(f"/api/studies/{study}/team/roster", json={"people": CLASS}, headers=PROF)
    assert r.status_code == 200, r.text
    return r.json()


def role(view, key):
    return next(r for r in view["roles"] if r["key"] == key)


async def test_six_roles_are_the_preset_groups_plus_customer_and_observer(client, study_obj, study):
    v = await six_roles(client, study)
    assert v["multi"] is True and v["version"] == 2
    keys = [r["key"] for r in v["roles"]]
    assert keys[:6] == ["team_leader+systems_engineer", "mission_analyst", "payload_lead",
                        "power_engineer+thermal_engineer", "aocs_engineer+structures_engineer", "comms_engineer"]
    assert keys[-2:] == ["customer", "observer"]
    assert role(v, "power_engineer+thermal_engineer")["label"]["fr"] == "Puissance + Thermique"


async def test_everyone_as_customer_in_one_action(client, study_obj, study):
    await six_roles(client, study)
    await class_of_26(client, study)
    r = await client.post(f"/api/studies/{study}/team/roles/assign-all", json={"role": "customer"}, headers=PROF)
    assert r.status_code == 200, r.text
    assert len(r.json()["added"]) == 26
    cust = role(r.json()["team"], "customer")
    assert cust["count"] == 26
    # a customer writes a mission requirement, attributed to the person with the role
    ana = iap("ana.t@c2o.live", "Ana Testperson")
    r = await client.post("/api/requirements/", json={"study_id": study, "level": "mission", "text": "The mission shall image the Arctic weekly",
                                                      "code": "MIS-X1"}, headers=ana)
    assert r.status_code in (200, 201), r.text
    evs = (await client.get(f"/api/studies/{study}/team/events?limit=5", headers=PROF)).json()
    w = next(e for e in evs if e["action"] in ("write", "edit") and e["person_id"] == "iap:ana.t@c2o.live")
    assert w["seat_id"] == "customer" and w["person_name"] == "Ana Testperson"


async def test_only_the_instructor_assigns_when_instructors_are_listed(client, study_obj, study):
    await six_roles(client, study)
    r = await client.post(f"/api/studies/{study}/team/roles/assign", json={"role": "customer", "people": [{"name": "X", "email": "x@c2o.live"}]},
                          headers=iap("someone@c2o.live", "Someone"))
    assert r.status_code == 403 and r.json()["detail"]["code"] == "assign_not_allowed"


async def test_several_people_share_a_role_and_one_person_holds_two_roles(client, study_obj, study):
    root = await make_element(client, study, "Mission", "mission")
    sc = await make_element(client, study, "Spacecraft", "system", parent_id=root["id"])
    eps = await make_element(client, study, "EPS", "subsystem", parent_id=sc["id"], subsystem_domain="power")
    await six_roles(client, study)
    await class_of_26(client, study)
    pw = ["iap:bram.t@c2o.live", "iap:chloe.t@c2o.live", "iap:dev.t@c2o.live"]
    r = await client.post(f"/api/studies/{study}/team/roles/assign", json={"role": "power_engineer+thermal_engineer", "person_ids": pw}, headers=PROF)
    assert r.status_code == 200, r.text
    r = await client.post(f"/api/studies/{study}/team/roles/assign", json={"role": "comms_engineer", "person_ids": [pw[0]]}, headers=PROF)
    team = r.json()["team"]
    assert role(team, "power_engineer+thermal_engineer")["count"] == 3
    bram = iap("bram.t@c2o.live", "Bram Testperson")
    me = (await client.get(f"/api/studies/{study}/team", headers=bram)).json()["me"]
    assert set(me["roles"]) == {"power_engineer+thermal_engineer", "comms_engineer"}
    # switch role without signing out
    r = await client.post(f"/api/studies/{study}/team/role/active", json={"role": "comms_engineer"}, headers=bram)
    assert r.status_code == 200 and r.json()["me"]["active"] == "comms_engineer"
    # both power people edit the EPS directly (same permissions), each attributed to the person
    chloe = iap("chloe.t@c2o.live", "Chloé Testperson", seat="power_engineer")
    r = await client.patch(f"/api/elements/{eps['id']}", json={"version": eps["version"], "mass_kg": 1.2}, headers=chloe)
    assert r.status_code == 200, r.text
    dev = iap("dev.t@c2o.live", "Dev Testperson", seat="power_engineer")
    # Dev edits from the version he loaded before Chloé's change: a conflict that names Chloé
    r = await client.patch(f"/api/elements/{eps['id']}", json={"version": eps["version"], "mass_kg": 1.5}, headers=dev)
    assert r.status_code == 409
    d = r.json()["detail"]
    assert d["error"] == "version_conflict" and d["last_change"]["person_name"] == "Chloé Testperson"
    assert d["last_change"]["seat_id"] == "power_engineer"
    r = await client.patch(f"/api/elements/{eps['id']}", json={"version": d["current_version"], "mass_kg": 1.5}, headers=dev)
    assert r.status_code == 200
    evs = [e for e in (await client.get(f"/api/studies/{study}/team/events", headers=PROF)).json() if e["action"] == "edit"]
    assert {e["person_name"] for e in evs} >= {"Chloé Testperson", "Dev Testperson"}
    assert {e["seat_id"] for e in evs} == {"power_engineer"}


async def test_replace_and_remove(client, study_obj, study):
    await six_roles(client, study)
    await class_of_26(client, study)
    await client.post(f"/api/studies/{study}/team/roles/assign-all", json={"role": "customer"}, headers=PROF)
    r = await client.post(f"/api/studies/{study}/team/roles/assign", json={"role": "customer", "person_ids": ["iap:ana.t@c2o.live"], "mode": "replace"}, headers=PROF)
    assert role(r.json()["team"], "customer")["count"] == 1
    r = await client.post(f"/api/studies/{study}/team/roles/assign", json={"role": "customer", "person_ids": ["iap:ana.t@c2o.live"], "mode": "remove"}, headers=PROF)
    assert role(r.json()["team"], "customer")["count"] == 0


async def test_standalone_owner_assigns_and_typed_names_bind(client, study_obj, study, monkeypatch):
    monkeypatch.delenv("SPACECDF_INSTRUCTORS", raising=False)
    owner = {"X-C2O-Client": "laptop-owner", "X-C2O-Name": "Owner"}
    r = await client.post(f"/api/studies/{study}/team/preset", json={"team_size": "4"}, headers=owner)
    assert r.status_code == 200 and r.json()["owner"]["person_id"] == "local:laptop-owner"
    r = await client.post(f"/api/studies/{study}/team/roster", json={"text": "Ana Ruiz\nBen Okafor, ben@c2o.live\n"}, headers=owner)
    assert r.status_code == 200, r.text
    ids = {p["id"] for p in r.json()["roster"]}
    assert {"name:ana-ruiz", "iap:ben@c2o.live"} <= ids
    r = await client.post(f"/api/studies/{study}/team/roles/assign", json={"role": "mission_analyst", "person_ids": ["name:ana-ruiz"]}, headers=owner)
    assert r.status_code == 200, r.text
    # Ana's laptop joins with the typed name: she gets the role
    ana = {"X-C2O-Client": "ana-laptop", "X-C2O-Name": "Ana%20%20Ruiz"}
    me = (await client.get(f"/api/studies/{study}/team", headers=ana)).json()["me"]
    assert me["roles"] == ["mission_analyst+payload_lead"]
    # someone else may not assign
    r = await client.post(f"/api/studies/{study}/team/roles/assign", json={"role": "customer", "person_ids": ["iap:ben@c2o.live"]}, headers=ana)
    assert r.status_code == 403


async def test_level_in_work(client, study_obj, study):
    await six_roles(client, study)
    r = await client.get(f"/api/studies/{study}/team/level", headers=PROF)
    assert r.json()["current"] == "mission"
    r = await client.put(f"/api/studies/{study}/team/level", json={"level": "segment"}, headers=PROF)
    assert r.status_code == 200 and r.json()["current"] == "segment" and r.json()["above"] == "mission"
    r = await client.put(f"/api/studies/{study}/team/level", json={"level": "subsystem"}, headers=iap("x@c2o.live", "X"))
    assert r.status_code == 403
    assert (await client.put(f"/api/studies/{study}/team/level", json={"level": "galaxy"}, headers=PROF)).status_code == 422


async def test_version1_document_is_migrated(client, study_obj, study):
    from spacecdf_server.db.engine import get_session_factory
    from spacecdf_server.db.models import StudyTeamRow
    from spacecdf_server.seats import store
    v1 = {"enabled": True, "preset": "9", "optional": [], "groups": [[s] for s in
          ("team_leader", "systems_engineer", "mission_analyst", "payload_lead", "power_engineer", "aocs_engineer",
           "comms_engineer", "thermal_engineer", "structures_engineer")],
          "holdings": {"team_leader": [{"person_id": "iap:tl@c2o.live", "name": "Tess", "verified": True, "since": "2026-11-01T10:00:00+00:00", "assigned_by": "self"}],
                       "power_engineer": [{"person_id": "iap:pw@c2o.live", "name": "Pat", "verified": True, "since": "2026-11-01T10:00:00+00:00", "assigned_by": "self"}]},
          "locked": {}, "requests": {}, "hands": {}, "frozen": None, "timer": None, "messages": [], "signoffs": {},
          "subscriptions": {}, "wanted": {}, "active": {}}
    async with get_session_factory()() as s:
        s.add(StudyTeamRow(study_id=study, state_json=v1))
        await s.commit()
    store.reset_memory()
    v = (await client.get(f"/api/studies/{study}/team", headers=PROF)).json()
    assert v["version"] == 2 and v["multi"] is True
    assert v["owner"]["person_id"] == "iap:tl@c2o.live"
    # Pat keeps Power; a second person may now join the role
    r = await client.post(f"/api/studies/{study}/team/roles/assign", json={"role": "power_engineer", "people": [{"name": "Quinn", "email": "q@c2o.live"}]}, headers=PROF)
    assert role(r.json()["team"], "power_engineer")["count"] == 2
    async with get_session_factory()() as s:
        row = await s.get(StudyTeamRow, study)
        assert row.state_json["version"] == 2


async def test_registry_fixture_sync(client, study_obj, study, tmp_path, monkeypatch):
    import json
    fx = {"people": [{"id": "ana-t", "given_name": "Ana", "family_name": "Testperson", "account": "ana.t@c2o.live", "preferred_language": "fr", "level": "ug", "status": "active"},
                     {"id": "bram-t", "given_name": "Bram", "family_name": "Testperson", "account": "bram.t@c2o.live", "preferred_language": "en", "level": "grad", "status": "active"}],
          "classes": [{"id": "sys5186-w27", "roster": ["ana-t", "bram-t"],
                       "design_roles": {"customer": ["ana-t", "bram-t"], "power_engineer": ["bram-t"], "nonsense": ["ana-t"]}}]}
    p = tmp_path / "registry_fixture.json"
    p.write_text(json.dumps(fx), encoding="utf-8")
    monkeypatch.setenv("SPACECDF_REGISTRY_FIXTURE", str(p))
    await six_roles(client, study)
    r = await client.post(f"/api/studies/{study}/team/roles/sync", json={"class_id": "sys5186-w27"}, headers=PROF)
    assert r.status_code == 200, r.text
    out = r.json()
    assert out["unknown_roles"] == ["nonsense"]
    assert role(out["team"], "customer")["count"] == 2
    assert [p["name"] for p in role(out["team"], "power_engineer+thermal_engineer")["people"]] == ["Bram Testperson"]
    assert out["team"]["self_claim"] is False
    # with the registry configured, a student cannot self-claim
    r = await client.post(f"/api/studies/{study}/team/claim", json={"seats": ["payload_lead"]}, headers=iap("ana.t@c2o.live"))
    assert r.status_code == 403


async def test_scope_and_level_filtered_lists(client, study_obj, study):
    root = await make_element(client, study, "Mission", "mission")
    seg = await make_element(client, study, "Space Segment", "segment", parent_id=root["id"])
    sc = await make_element(client, study, "Spacecraft", "system", parent_id=seg["id"])
    await make_element(client, study, "EPS", "subsystem", parent_id=sc["id"], subsystem_domain="power")
    await six_roles(client, study)
    await client.put(f"/api/studies/{study}/team/level", json={"level": "segment"}, headers=PROF)
    r = await client.get(f"/api/studies/{study}/elements?level=current", headers=PROF)
    assert [e["name"] for e in r.json()] == ["Space Segment"]
    r = await client.get(f"/api/studies/{study}/elements?level=segment&level_mode=upto", headers=PROF)
    assert {e["name"] for e in r.json()} == {"Mission", "Space Segment"}
    r = await client.get(f"/api/studies/{study}/team/scope", headers=PROF)
    assert r.json()["level"] == "segment" and r.json()["above"] == "mission"
    assert "level=segment" in r.json()["filters"]["issues"]
    r = await client.get(f"/api/logbook/decisions?study_id={study}&level=system", headers=PROF)
    assert r.status_code == 200 and r.json()["decisions"] and all(d["level"] == "system" for d in r.json()["decisions"])


async def test_registry_sync_with_wp4_fixture(client, study_obj, study, monkeypatch):
    """The shared fixture of WP4 (shared/registry_fixture.json, invented people)."""
    from pathlib import Path
    fx = Path(__file__).resolve().parents[3] / "shared" / "registry_fixture.json"
    if not fx.is_file():
        pytest.skip("shared/registry_fixture.json not present")
    monkeypatch.setenv("SPACECDF_REGISTRY_FIXTURE", str(fx))
    await six_roles(client, study)
    r = await client.post(f"/api/studies/{study}/team/roles/sync", json={"class_id": "orbit-north-2027w"}, headers=PROF)
    assert r.status_code == 200, r.text
    out = r.json()
    t = out["team"]
    assert t["preset"] == "9" and out["unknown_roles"] == []
    assert role(t, "customer")["count"] == 26
    assert role(t, "systems_engineer")["count"] == 4
    names = {p["name"] for p in role(t, "team_leader")["people"]}
    assert names == {"Étienne Gagnon", "Priya Raman"}
