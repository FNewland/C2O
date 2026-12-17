"""Direct edits of registered values (owner decision, 16 Dec 2026): free before the first saved gate baseline;
after it the mission definition editor, the orbit trade and the link budget are refused and the change goes
through a register request. The instructor and a study without seats still write directly."""
from __future__ import annotations

import pytest

from tests.test_api.test_parameter_register import (CHLOE, DEV, EVA, PROF, _seat_env, by_key, raise_, reg,  # noqa: F401
                                                    spacecraft, team)


SEAT = {"chloe.t@c2o.live": "mission_analyst", "dev.t@c2o.live": "systems_engineer", "eva.t@c2o.live": "comms_engineer"}


async def patch(client, study, body, headers):
    """PATCH /mission as the person in the seat they hold (the editor always acts in a seat)."""
    email = headers["X-Goog-Authenticated-User-Email"].split(":", 1)[1]
    if email in SEAT:
        r = await client.post(f"/api/studies/{study}/team/claim", json={"seats": [SEAT[email]]}, headers=headers)
        assert r.status_code == 200, r.text
        headers = {**headers, "X-C2O-Seat": SEAT[email]}
    return await client.patch(f"/api/studies/{study}/mission", json=body, headers=headers)


async def altitude(client, study) -> float:
    return (await client.get(f"/api/studies/{study}")).json()["requirements"]["orbit"]["altitude_km"]


async def test_free_before_a_baseline_then_a_request_is_required(client, study_obj, study):
    from spacecdf_server.db.gate_baseline_repo import save_baseline
    await spacecraft(client, study)
    await team(client, study)
    start = await altitude(client, study)

    r = await patch(client, study, {"orbit": {"altitude_km": start + 20}}, CHLOE)          # the first weeks: as before
    assert r.status_code == 200, r.text
    assert await altitude(client, study) == start + 20

    await save_baseline(study, "srr", "c2o_3gate", "Dev Testperson", {}, {"gate": "srr"})
    r = await patch(client, study, {"orbit": {"altitude_km": start + 40}}, CHLOE)          # the owning seat itself
    assert r.status_code == 409, r.text
    d = r.json()["detail"]
    assert d["code"] == "register_request_required" and d["baseline"]["gate"] == "srr"
    keys = {p["key"]: p for p in d["parameters"]}
    assert keys["orbit.altitude_km"]["from"] == start + 20 and keys["orbit.altitude_km"]["to"] == start + 40
    assert "SRR" in d["message"]["en"] and "Rien n'a été modifié" in d["message"]["fr"]
    assert await altitude(client, study) == start + 20                                     # nothing changed
    assert (await patch(client, study, {"orbit": {"altitude_km": start + 40}}, DEV)).status_code == 409   # Systems too

    # the same change through the register: the owner agrees, Systems decides, and the value moves
    req = await raise_(client, study, "orbit.altitude_km", start + 40, EVA)
    rid = req.json()["request"]["id"] if "request" in req.json() else req.json()["id"]
    assert (await client.post(f"/api/studies/{study}/team/register/requests/{rid}/agree", json={"decision": "agree"}, headers=CHLOE)).status_code == 200
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/decide", json={"decision": "approve", "reason": "Agreed at the review"}, headers=DEV)
    assert r.status_code == 200, r.text
    assert await altitude(client, study) == start + 40


async def test_what_stays_free_after_a_baseline(client, study_obj, study):
    from spacecdf_server.db.gate_baseline_repo import save_baseline
    await spacecraft(client, study)
    await team(client, study)
    await save_baseline(study, "srr", "c2o_3gate", "Dev Testperson", {}, {"gate": "srr"})
    start = await altitude(client, study)
    # a field of the mission definition that is not in the register
    r = await patch(client, study, {"mission_need": {"problem_statement": "A clearer statement of the need."}}, CHLOE)
    assert r.status_code == 200, r.text
    # a registered field sent with its present value changes nothing, so it is not a request
    assert (await patch(client, study, {"orbit": {"altitude_km": start}}, CHLOE)).status_code == 200
    # the instructor writes directly (an override, logged as before)
    r = await patch(client, study, {"orbit": {"altitude_km": start + 5}}, PROF)
    assert r.status_code == 200 and await altitude(client, study) == start + 5
    # an invalid patch is still a validation error, not a register refusal
    assert (await patch(client, study, {"orbit": {"altitude_km": -10}}, CHLOE)).status_code == 422


async def test_a_study_without_seats_is_never_blocked(client, study_obj, study, monkeypatch):
    from spacecdf_server.db.gate_baseline_repo import save_baseline
    await save_baseline(study, "srr", "c2o_3gate", "someone", {}, {"gate": "srr"})
    start = await altitude(client, study)
    r = await client.patch(f"/api/studies/{study}/mission", json={"orbit": {"altitude_km": start + 15}})
    assert r.status_code == 200, r.text
    assert await altitude(client, study) == start + 15


def test_mission_changes_lists_only_registered_values_that_differ():
    from spacecdf_server.services import parameter_register as pr
    before = {"orbit": {"altitude_km": 500, "inclination_deg": 97.4, "orbit_type": "SSO"}, "target_mass_kg": 12, "name": "A"}
    after = {"orbit": {"altitude_km": 550, "inclination_deg": 97.6, "orbit_type": "SSO"}, "target_mass_kg": 12, "name": "B"}
    ch = pr.mission_changes(pr.mission_values(before), pr.mission_values(after))
    assert [c["key"] for c in ch] == ["orbit.altitude_km", "orbit.inclination_deg"]
    assert ch[0]["from"] == 500 and ch[0]["to"] == 550 and ch[0]["unit"] == "km" and ch[0]["name"]["fr"]
