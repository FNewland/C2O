"""API audit 2026-12-14, faults reported by the browser walk and the logic audit.

Fixture people only (``*.example``).
"""
from __future__ import annotations

import importlib.util

import pytest

from tests.test_api.conftest import make_element

PROF = {"X-Goog-Authenticated-User-Email": "accounts.google.com:prof@school.example", "X-C2O-Name": "Prof"}


def iap(email: str, name: str = "Student") -> dict:
    return {"X-Goog-Authenticated-User-Email": f"accounts.google.com:{email}", "X-C2O-Name": name}


@pytest.fixture()
def seats_env(monkeypatch):
    from spacecdf_server.seats import store
    from spacecdf_server.seats.instructor import invalidate_gate_cache
    monkeypatch.setenv("SPACECDF_INSTRUCTORS", "prof@school.example")
    monkeypatch.delenv("SMO_INSTRUCTORS", raising=False)
    store.reset_memory()
    invalidate_gate_cache()
    yield
    store.reset_memory()


async def test_data_budget_with_tmtc_rows_and_no_modes(client, study_obj, study):
    """TM/TC rows proposed and accepted before any mode exists: was 500 (mode_keys(None))."""
    await make_element(client, study, "Mission", "mission")
    assert (await client.post(f"/api/studies/{study}/cdr/propose", json={})).status_code == 200
    assert (await client.post(f"/api/studies/{study}/cdr/accept-all", json={})).status_code == 200
    r = await client.get(f"/api/studies/{study}/data-budget")
    assert r.status_code == 200, r.text[:300]


@pytest.mark.skipif(importlib.util.find_spec("capellambse") is not None, reason="capellambse is installed here")
async def test_model_exports_without_capellambse_answer_501(client, study_obj, study):
    await make_element(client, study, "Mission", "mission")
    for path in ("export/capella.zip", "export/capella/summary", "export/ecss-10-25.zip", "export/model.sysml"):
        r = await client.get(f"/api/studies/{study}/{path}")
        assert r.status_code == 501, (path, r.status_code, r.text[:200])
        d = r.json()["detail"]
        assert d["error"] == d["code"] == "exporter_unavailable" and d["missing"], d


async def test_gate_diff_without_a_baseline_pair_is_an_answer(client, study_obj, study):
    r = await client.get(f"/api/studies/{study}/gate-baselines/diff?gate=pdr")
    if r.status_code == 404 and "Unknown review gate" in r.text:
        r = await client.get(f"/api/studies/{study}/gate-baselines/diff?gate=srr")
    assert r.status_code == 200, r.text
    assert r.json()["changes"] is None and r.json()["reason"] == "no_baseline_pair"


async def test_interface_dry_run_is_a_read(client, study_obj, study, seats_env):
    from spacecdf_server.routers import elements
    r = await client.post(f"/api/studies/{study}/team/preset", json={"team_size": "9"}, headers=PROF)
    assert r.status_code == 200
    stranger = iap("visitor@school.example", "Vic")
    before = {k: dict(v) for k, v in elements._interfaces.items()}
    r = await client.post(f"/api/studies/{study}/interfaces/propose", json={"dry_run": True}, headers=stranger)
    assert r.status_code == 200, r.text
    assert {k: dict(v) for k, v in elements._interfaces.items()} == before
    r = await client.post(f"/api/studies/{study}/interfaces/propose", json={"dry_run": False}, headers=stranger)
    assert r.status_code == 403 and r.json()["detail"]["code"] == "no_seat"


async def test_allocations_follow_element_ownership(client, study_obj, study, seats_env):
    from spacecdf_server.routers import elements
    assert (await client.post(f"/api/studies/{study}/team/preset", json={"team_size": "9"}, headers=PROF)).status_code == 200
    assert (await client.post(f"/api/studies/{study}/team/settings", json={"multi": False}, headers=PROF)).status_code == 200
    power, thermal, systems = (iap("p@school.example", "Pat"), iap("t@school.example", "Tess"),
                               iap("s@school.example", "Sol"))
    for who, seat in ((power, "power_engineer"), (thermal, "thermal_engineer"), (systems, "systems_engineer")):
        r = await client.post(f"/api/studies/{study}/team/claim", json={"seats": [seat]}, headers=who)
        assert r.status_code == 200, r.text
    tree = (await client.post(f"/api/studies/{study}/product-tree/default", json={}, headers=PROF)).json()
    assert tree.get("created")
    sc = next(e for e in elements._elements.values() if e["study_id"] == study and e["element_type"] == "system")
    r = await client.post(f"/api/elements/?study_id={study}", headers=PROF, json={
        "name": "EPS", "element_type": "subsystem", "parent_id": sc["id"], "subsystem_domain": "power"})
    eps = r.json()
    body = {"budget_type": "power", "allocation_value": 12.0}
    r = await client.post(f"/api/elements/{eps['id']}/allocations", json=body, headers=thermal)
    assert r.status_code == 409 and r.json()["detail"]["code"] == "owned_by_other_seat", r.text
    assert (await client.post(f"/api/elements/{eps['id']}/allocations", json=body, headers=power)).status_code == 200
    assert (await client.post(f"/api/elements/{eps['id']}/allocations", json=body, headers=systems)).status_code == 200
    r = await client.delete(f"/api/elements/{eps['id']}/allocations/power", headers=thermal)
    assert r.status_code == 409


def test_evidence_counts_and_french_spacing():
    from spacecdf_server.services.se_deliverables import E, ne, nf
    assert ne(1, "stakeholder", "stakeholders") == "1 stakeholder"
    assert ne(0, "stakeholder", "stakeholders") == "0 stakeholders"
    assert nf(1, "partie prenante", "parties prenantes") == "1 partie prenante"
    assert nf(0, "partie prenante", "parties prenantes") == "0 partie prenante"
    assert nf(2, "partie prenante", "parties prenantes") == "2 parties prenantes"
    fr = E("x", "3 modèles : A ; B")["fr"]
    assert " :" in fr and " ;" in fr and " :" not in fr


def test_conflict_message_french_spacing():
    from spacecdf_server.routers._locking import MESSAGE
    assert " :" not in MESSAGE["fr"] and " :" in MESSAGE["fr"]
