"""The parameter register (December 2026; services/parameter_register.py, routers/register.py):
the master list, the rule for a change (anyone on the team raises a request, the owning seat
agrees, the systems engineer decides, the instructor can override), the value log and its
sampling, the back-fill from saved baselines and the export. Invented people only."""
from __future__ import annotations

import asyncio
from datetime import datetime
from urllib.parse import quote

import pytest
import yaml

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
CHLOE = iap("chloe.t@c2o.live", "Chloé Testperson")      # Mission analysis: owns the orbit
DEV = iap("dev.t@c2o.live", "Dev Testperson")            # Team leader + Systems: decides
EVA = iap("eva.t@c2o.live", "Eva Testperson")            # Comms
OUTSIDER = iap("zed.t@c2o.live", "Zed Testperson")       # signed in, not on the team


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
    for role, people in (("power_engineer+thermal_engineer", ["ana.t"]), ("mission_analyst", ["chloe.t"]),
                         ("team_leader+systems_engineer", ["dev.t"]), ("comms_engineer", ["eva.t"])):
        r = await client.post(f"/api/studies/{study}/team/roles/assign", headers=PROF, json={
            "role": role, "people": [{"name": p.split(".")[0].title() + " Testperson", "email": f"{p}@c2o.live"} for p in people]})
        assert r.status_code == 200, r.text


async def spacecraft(client, study, battery: bool = True) -> dict:
    root = await make_element(client, study, "Mission", "mission")
    sc = await make_element(client, study, "Spacecraft", "system", parent_id=root["id"])
    eps = await make_element(client, study, "EPS", "subsystem", parent_id=sc["id"], subsystem_domain="power")
    out = {"root": root, "sc": sc, "eps": eps}
    if battery:
        out["battery"] = await unit(client, study, eps["id"], "Battery", "power", mass_kg=0.5)
    return out


async def unit(client, study, parent, name, domain, **fields) -> dict:
    r = await client.post(f"/api/elements/?study_id={study}", json={
        "name": name, "element_type": "component", "parent_id": parent, "subsystem_domain": domain, **fields})
    assert r.status_code == 200, r.text
    return r.json()


def by_key(view: dict) -> dict:
    return {p["key"]: p for p in view["parameters"]}


async def reg(client, study, headers=None) -> dict:
    r = await client.get(f"/api/studies/{study}/register", headers=headers or {})
    assert r.status_code == 200, r.text
    return r.json()


async def raise_(client, study, key, value, headers, reason="A reason the team can check"):
    return await client.post(f"/api/studies/{study}/team/register/requests", headers=headers,
                             json={"key": key, "value": value, "reason": reason})


# ─── the list ────────────────────────────────────────────────────────────────

def test_the_list_is_sound_and_bilingual():
    from spacecdf_server.seats import config as seats_cfg
    from spacecdf_server.services import parameter_register as pr
    data = pr.load()
    assert pr.validate(data) == []
    keys = [p["key"] for p in data["parameters"]]
    assert len(keys) == len(set(keys)) >= 35
    for must in ("mass.cbe_kg", "mass.with_system_margin_kg", "mass.limit_kg", "geometry.form_factor",
                 "orbit.altitude_km", "orbit.inclination_deg", "orbit.type", "orbit.ltan",
                 "mission.design_lifetime_years", "aero.drag_area_m2", "aero.drag_coefficient", "inertia.ixx_kgm2",
                 "power.bus_voltage_v", "power.orbit_average_w", "power.peak_w", "data.downlink_rate_bps",
                 "data.demand_mb_per_day", "link.downlink_frequency_mhz", "thermal.operating_min_c",
                 "launch.axial_load_g"):
        assert must in keys, must
    for p in data["parameters"]:
        assert p["name"]["en"] and p["name"]["fr"] and p["name"]["en"] != p["name"]["fr"] or p["key"] == "geometry.form_factor"
        assert p["owner"] in seats_cfg.seat_ids()
    assert {d["id"] for d in data["disciplines"]} >= {p["discipline"] for p in data["parameters"]}


async def test_an_unknown_value_is_unknown_not_zero(client, study_obj, study):
    v = by_key(await reg(client, study))                 # no equipment, nothing typed
    for key in ("mass.cbe_kg", "mass.with_system_margin_kg", "power.orbit_average_w", "power.peak_w",
                "inertia.ixx_kgm2", "aero.drag_area_m2", "power.bus_voltage_v", "geometry.form_factor",
                "geometry.size_x_mm", "data.downlink_rate_bps"):
        assert v[key]["value"] is None and v[key]["known"] is False, key
    # what the mission definition holds is known from the start
    assert v["orbit.altitude_km"]["value"] == 500.0 and v["orbit.altitude_km"]["source"] == "mission"
    assert v["mission.design_lifetime_years"]["value"] == 3.0
    # nothing was recorded for a value that was never known
    h = (await client.get(f"/api/studies/{study}/register/history?keys=mass.cbe_kg,orbit.altitude_km")).json()
    pts = {s["key"]: s["points"] for s in h["series"]}
    assert pts["mass.cbe_kg"] == [] and [p["value"] for p in pts["orbit.altitude_km"]] == [500.0]
    assert pts["orbit.altitude_km"][0]["cause"] == "initial"


async def test_each_entry_reports_value_source_status_owner_rule_and_tools(client, study_obj, study):
    await spacecraft(client, study)
    await team(client, study)
    view = await reg(client, study, EVA)
    v = by_key(view)
    m = v["mass.cbe_kg"]
    assert m["value"] == pytest.approx(0.5) and m["unit"] == "kg" and m["source"] == "key_number"
    assert m["status"] == "working" and m["changeable"] is False and m["can_request"] is False
    assert m["owner_seat"] == "systems_engineer" and m["version"] == 1 and m["last_change"]["cause"] == "initial"
    a = v["orbit.altitude_km"]
    assert a["owner_seat"] == "mission_analyst" and a["deciding_seat"] == "systems_engineer"
    assert a["owner_label"]["fr"] and a["source_label"]["fr"] == "définition de mission"
    assert a["can_request"] is True and a["can_agree"] is False and a["can_decide"] is False and a["can_set"] is False
    assert "orbenv" in a["tools"] and "adcsbud" in a["tools"]
    assert view["rule"]["en"].startswith("Anyone on the team") and view["rule"]["fr"]
    assert view["counts"]["total"] == len(view["parameters"]) and view["counts"]["typed"] >= 8
    # the owner and the decider see their own part of the rule
    assert by_key(await reg(client, study, CHLOE))["orbit.altitude_km"]["can_agree"] is True
    d = by_key(await reg(client, study, DEV))["orbit.altitude_km"]
    assert d["can_decide"] is True and d["can_set"] is False
    assert by_key(await reg(client, study, PROF))["orbit.altitude_km"]["can_set"] is True
    # a small team merges seats: Thermal's limits are owned by the seat that carries them
    assert v["thermal.operating_min_c"]["owner_seat"] in ("thermal_engineer", "power_engineer")


# ─── the rule for a change ────────────────────────────────────────────────────

async def test_request_owner_agrees_systems_decides(client, study_obj, study):
    await spacecraft(client, study)
    await team(client, study)
    await reg(client, study, EVA)
    # anyone on the team raises a request, here Comms against the orbit Mission analysis owns
    r = await raise_(client, study, "orbit.altitude_km", 550, EVA, "The 550 km rideshare is the one we can book")
    assert r.status_code == 201, r.text
    req = r.json()
    assert req["state"] == "raised" and req["proposed"] == 550.0 and req["was"] == 500.0 and req["unit"] == "km"
    assert req["owner_seat"] == "mission_analyst" and req["raised_by"] == "Eva Testperson"
    rid = req["id"]
    assert req["awaiting"] == "owner" and req["can_withdraw"] is True
    assert study_obj.requirements.orbit.altitude_km == 500.0          # nothing changes until it is decided
    dup = await raise_(client, study, "orbit.altitude_km", 550, ANA)   # the same proposal is not raised twice
    assert dup.status_code == 409 and dup.json()["detail"]["code"] == "duplicate" and dup.json()["detail"]["request_id"] == rid
    assert by_key(await reg(client, study, EVA))["orbit.altitude_km"]["open_requests"] == 1
    # Systems cannot approve before the owning seat agreed
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/decide", headers=DEV,
                          json={"decision": "approve", "reason": "Looks fine to me"})
    assert r.status_code == 409 and r.json()["detail"]["code"] == "owner_not_agreed"
    # only the owning seat answers for it
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/agree", headers=EVA,
                          json={"decision": "agree"})
    assert r.status_code == 403 and r.json()["detail"]["code"] == "owner_only"
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/agree", headers=CHLOE,
                          json={"decision": "agree", "note": "Revisit stays under two days"})
    assert r.status_code == 200 and r.json()["state"] == "agreed" and r.json()["agreement"]["by"] == "Chloé Testperson"
    seen = (await client.get(f"/api/studies/{study}/register/requests?status=pending", headers=DEV)).json()["requests"][0]
    assert seen["awaiting"] == "decision" and seen["can_approve"] is True and seen["can_agree"] is False
    # the owning seat does not decide
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/decide", headers=CHLOE,
                          json={"decision": "approve", "reason": "I agree with myself"})
    assert r.status_code == 403 and r.json()["detail"]["code"] == "systems_only"
    # a decision needs a reason
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/decide", headers=DEV,
                          json={"decision": "approve", "reason": ""})
    assert r.status_code == 422
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/decide", headers=DEV,
                          json={"decision": "approve", "reason": "Launch booking fixes the altitude"})
    assert r.status_code == 200, r.text
    out = r.json()
    assert out["state"] == "approved" and out["override"] is False and out["decision"]["by"] == "Dev Testperson"
    assert study_obj.requirements.orbit.altitude_km == 550.0          # set once, in the mission definition
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/decide", headers=DEV,
                          json={"decision": "reject", "reason": "Changed my mind"})
    assert r.status_code == 409 and r.json()["detail"]["code"] == "already_decided"
    # the log: the value, when, by whom, under which request
    d = (await client.get(f"/api/studies/{study}/register/parameters/orbit.altitude_km", headers=EVA)).json()
    assert d["parameter"]["value"] == 550.0 and d["parameter"]["version"] == 2 and d["parameter"]["open_requests"] == 0
    newest, first = d["values"][0], d["values"][-1]
    assert (newest["value"], newest["cause"], newest["request_id"], newest["by"], newest["seat"]) == \
        (550.0, "request", rid, "Dev Testperson", "systems_engineer")
    assert newest["request_title"] and (first["value"], first["cause"]) == (500.0, "initial")
    assert d["requests"][0]["id"] == rid and d["requests"][0]["state"] == "approved"
    # the SSO inclination SpaceCDF recomputed with the altitude is logged with the request, not as a request
    inc = (await client.get(f"/api/studies/{study}/register/parameters/orbit.inclination_deg", headers=EVA)).json()
    assert inc["values"][0]["cause"] == "recompute" and inc["values"][0]["with_request"] == rid
    assert inc["values"][0]["value"] != inc["values"][-1]["value"]
    # both steps are in the decision log
    log = (await client.get(f"/api/studies/{study}/team/decisions?scope=team", headers=DEV)).json()["entries"]
    assert any(e["kind"] == "proposal" and e["data"].get("register_key") == "orbit.altitude_km" for e in log)
    assert any(e["kind"] == "review" and e["choice"].startswith("Approved") for e in log)


async def test_a_rejected_request_stays_in_the_log_and_changes_nothing(client, study_obj, study):
    await spacecraft(client, study)
    await team(client, study)
    rid = (await raise_(client, study, "mission.design_lifetime_years", 5, ANA)).json()["id"]
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/decide", headers=DEV,
                          json={"decision": "reject", "reason": "The battery cannot carry five years"})
    assert r.status_code == 200 and r.json()["state"] == "rejected"      # Systems may reject at any time
    assert study_obj.requirements.design_lifetime_years == 3.0
    d = (await client.get(f"/api/studies/{study}/register/parameters/mission.design_lifetime_years", headers=ANA)).json()
    assert [x["value"] for x in d["values"]] == [3.0]
    assert d["requests"][0]["state"] == "rejected" and d["requests"][0]["decision"]["reason"].startswith("The battery")
    r = await client.get(f"/api/studies/{study}/register/requests?status=rejected", headers=ANA)
    assert [q["id"] for q in r.json()["requests"]] == [rid]
    # the author withdraws an open request; nobody else does
    rid2 = (await raise_(client, study, "mission.design_lifetime_years", 4, ANA)).json()["id"]
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid2}/withdraw", headers=EVA)
    assert r.status_code == 403
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid2}/withdraw", headers=ANA)
    assert r.status_code == 200 and r.json()["state"] == "withdrawn"


async def test_objection_blocks_systems_and_the_instructor_overrides(client, study_obj, study):
    await spacecraft(client, study)
    await team(client, study)
    rid = (await raise_(client, study, "orbit.altitude_km", 600, EVA)).json()["id"]
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/agree", headers=CHLOE,
                          json={"decision": "object"})
    assert r.status_code == 422 and r.json()["detail"]["code"] == "reason_required"
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/agree", headers=CHLOE,
                          json={"decision": "object", "note": "The decay time passes 25 years at 600 km"})
    assert r.json()["state"] == "objected"
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/decide", headers=DEV,
                          json={"decision": "approve", "reason": "We need the swath"})
    assert r.status_code == 409 and r.json()["detail"]["state"] == "objected"
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/decide", headers=PROF,
                          json={"decision": "approve", "reason": "Exercise: fly the higher orbit and see the disposal case"})
    assert r.status_code == 200 and r.json()["override"] is True and r.json()["decision"]["override"] is True
    assert study_obj.requirements.orbit.altitude_km == 600.0
    d = (await client.get(f"/api/studies/{study}/register/parameters/orbit.altitude_km", headers=EVA)).json()
    assert d["values"][0]["cause"] == "override" and d["values"][0]["seat"] == "instructor"


async def test_who_may_raise_and_who_may_set_without_a_request(client, study_obj, study):
    await spacecraft(client, study)
    await team(client, study)
    r = await raise_(client, study, "orbit.altitude_km", 520, OUTSIDER)
    assert r.status_code == 403 and r.json()["detail"]["code"] == "no_seat"
    r = await raise_(client, study, "orbit.altitude_km", 520, {})
    assert r.status_code in (401, 403)
    r = await raise_(client, study, "orbit.altitude_km", 520, EVA, reason="")
    assert r.status_code == 422 and r.json()["detail"]["code"] == "reason_required"
    r = await raise_(client, study, "orbit.altitude_km", 500, EVA)
    assert r.status_code == 409 and r.json()["detail"]["code"] == "no_change"
    r = await raise_(client, study, "mass.cbe_kg", 3.0, EVA)             # computed: change the equipment, not the sum
    assert r.status_code == 409 and r.json()["detail"]["code"] == "computed"
    r = await raise_(client, study, "no.such_key", 1, EVA)
    assert r.status_code == 404
    # nobody on the team sets a registered value without a request, the systems engineer included
    for who in (EVA, CHLOE, DEV):
        r = await client.put(f"/api/studies/{study}/team/register/parameters/orbit.altitude_km", headers=who,
                             json={"value": 520, "reason": "quicker this way"})
        assert r.status_code == 403 and r.json()["detail"]["code"] == "request_required"
    r = await client.put(f"/api/studies/{study}/team/register/parameters/orbit.altitude_km", headers=PROF,
                         json={"value": 520})
    assert r.status_code == 422                                          # an override gives its reason
    r = await client.put(f"/api/studies/{study}/team/register/parameters/orbit.altitude_km", headers=PROF,
                         json={"value": 520, "reason": "Class exercise 3 starts from 520 km"})
    assert r.status_code == 200, r.text
    assert study_obj.requirements.orbit.altitude_km == 520.0
    d = (await client.get(f"/api/studies/{study}/register/parameters/orbit.altitude_km", headers=EVA)).json()
    assert (d["values"][0]["cause"], d["values"][0]["by"], d["values"][0]["request_id"]) == ("override", "Prof", "")
    # a frozen study takes no request
    r = await client.post(f"/api/instructor/studies/{study}/freeze", headers=PROF, json={"frozen": True})
    assert r.status_code == 200, r.text
    r = await raise_(client, study, "orbit.altitude_km", 530, EVA)
    assert r.status_code == 423 and r.json()["detail"]["code"] == "study_frozen"


async def test_the_older_review_routes_follow_the_same_rule(client, study_obj, study):
    await spacecraft(client, study)
    await team(client, study)
    rid = (await raise_(client, study, "orbit.altitude_km", 540, EVA)).json()["id"]
    # the request is a proposal like the others (the team's inbox shows it)
    props = (await client.get(f"/api/studies/{study}/team/proposals", headers=CHLOE)).json()["proposals"]
    mine = next(p for p in props if p["id"] == rid)
    assert mine["kind"] == "register" and mine["can_review"] is False          # the owner agrees, it does not decide
    # the owning seat cannot accept or reject it through the pending-change inbox
    for action in ("accept", "reject"):
        r = await client.post(f"/api/studies/{study}/team/pending/{rid}/{action}", headers=CHLOE, json={"comment": "ok for me"})
        assert r.status_code == 409 and r.json()["detail"]["code"] == "register_request"
    # the proposals route applies the register's rule: no approval before the owner agreed
    r = await client.post(f"/api/studies/{study}/team/proposals/{rid}/decide", headers=DEV,
                          json={"decision": "accept", "reason": "Fine by Systems"})
    assert r.status_code == 409 and r.json()["detail"]["code"] == "owner_not_agreed"
    await client.post(f"/api/studies/{study}/team/register/requests/{rid}/agree", headers=CHLOE, json={"decision": "agree"})
    r = await client.post(f"/api/studies/{study}/team/proposals/{rid}/decide", headers=DEV,
                          json={"decision": "accept", "reason": "Fine by Systems"})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "accepted" and study_obj.requirements.orbit.altitude_km == 540.0


async def test_typed_parameter_range_request_and_solo_study(client, study_obj, study):
    await spacecraft(client, study)
    # a study without seats (a laptop): anyone sets a value, and it is logged as a direct edit
    r = await client.put(f"/api/studies/{study}/team/register/parameters/aero.drag_coefficient", json={"value": 9})
    assert r.status_code == 422 and r.json()["detail"]["code"] == "out_of_range"
    r = await client.put(f"/api/studies/{study}/team/register/parameters/aero.drag_coefficient", json={"value": "abc"})
    assert r.status_code == 422
    r = await client.put(f"/api/studies/{study}/team/register/parameters/aero.drag_coefficient", json={"value": 2.2})
    assert r.status_code == 200, r.text
    r = await client.put(f"/api/studies/{study}/team/register/parameters/mass.cbe_kg", json={"value": 2.2})
    assert r.status_code == 409 and r.json()["detail"]["code"] == "computed"
    v = by_key(await reg(client, study))
    assert v["aero.drag_coefficient"]["value"] == 2.2 and v["aero.drag_coefficient"]["last_change"]["cause"] == "direct"
    await team(client, study)
    # with seats: the typed value goes through a request; in this team Systems carries AOCS
    owner = by_key(await reg(client, study, DEV))["aero.drag_coefficient"]["owner_seat"]
    rid = (await raise_(client, study, "aero.drag_coefficient", 2.4, EVA, "Free molecular flow, flat plates")).json()["id"]
    if owner != "systems_engineer":
        r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/decide", headers=DEV,
                              json={"decision": "approve", "reason": "Agreed with the reference"})
        assert r.status_code == 409
        r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/agree", headers=PROF, json={"decision": "agree"})
        assert r.status_code == 200
    r = await client.post(f"/api/studies/{study}/team/register/requests/{rid}/decide", headers=DEV,
                          json={"decision": "approve", "reason": "Agreed with the reference"})
    assert r.status_code == 200, r.text
    h = (await client.get(f"/api/studies/{study}/register/history?keys=aero.drag_coefficient")).json()
    assert [(p["value"], p["cause"]) for p in h["series"][0]["points"]] == [(2.2, "direct"), (2.4, "request")]
    assert h["series"][0]["points"][1]["request_id"] == rid


# ─── the value log: sampling, baselines, back-fill ─────────────────────────────

async def test_a_computed_value_is_recorded_when_it_changes(client, study_obj, study):
    from spacecdf_server.services import parameter_register as pr
    parts = await spacecraft(client, study)
    assert len(await pr.sample(study)) > 0                         # first values
    assert await pr.sample(study) == []                            # nothing moved: nothing recorded
    pcdu = await unit(client, study, parts["eps"]["id"], "PCDU", "power", mass_kg=0.25)
    new = {r["key"]: r for r in await pr.sample(study)}
    assert new["mass.cbe_kg"]["value"] == pytest.approx(0.75) and new["mass.cbe_kg"]["version"] == 2
    assert new["mass.cbe_kg"]["cause"] == "recompute" and "orbit.altitude_km" not in new
    r = await client.patch(f"/api/elements/{parts['battery']['id']}", json={"mass_kg": 0.6})
    assert r.status_code == 200, r.text
    await pr.sample(study)
    h = (await client.get(f"/api/studies/{study}/register/history?keys=mass.cbe_kg,mass.with_system_margin_kg")).json()
    cbe = next(s for s in h["series"] if s["key"] == "mass.cbe_kg")
    assert [p["value"] for p in cbe["points"]] == pytest.approx([0.5, 0.75, 0.85])
    assert [p["version"] for p in cbe["points"]] == [1, 2, 3] and cbe["unit"] == "kg" and cbe["numeric"] is True
    ts = [datetime.fromisoformat(p["ts"]) for p in cbe["points"]]
    assert ts == sorted(ts) and ts[0].tzinfo is not None
    margin = next(s for s in h["series"] if s["key"] == "mass.with_system_margin_kg")
    assert len(margin["points"]) == 3 and margin["points"][-1]["value"] > 0.85
    # a unit removed again: the value that became unknown is recorded as unknown, never as zero
    for el in (parts["battery"], pcdu):
        r = await client.delete(f"/api/elements/{el['id']}")
        assert r.status_code == 200, r.text
    await pr.sample(study)
    h = (await client.get(f"/api/studies/{study}/register/history?keys=mass.cbe_kg")).json()
    assert h["series"][0]["points"][-1]["value"] is None


async def test_a_design_change_is_sampled_by_itself(client, study_obj, study, monkeypatch):
    from spacecdf_server.services import parameter_register as pr
    monkeypatch.setenv("SPACECDF_REGISTER_AUTOSAMPLE", "1")
    monkeypatch.setattr(pr, "SAMPLE_DELAY_S", 0.05)
    parts = await spacecraft(client, study, battery=False)
    await team(client, study)
    r = await client.post(f"/api/elements/?study_id={study}", headers=iap("ana.t@c2o.live", "Ana Testperson", "power_engineer"),
                          json={"name": "Battery", "element_type": "component", "parent_id": parts["eps"]["id"],
                                "subsystem_domain": "power", "mass_kg": 0.4})
    assert r.status_code == 200, r.text
    for _ in range(100):                                           # the sample is taken a moment later
        await asyncio.sleep(0.05)
        if study not in pr._pending_samples:
            break
    rows = [x for x in await pr.rows(study, "mass.cbe_kg") if not x["marker"]]
    assert rows and rows[-1]["value"] == pytest.approx(0.4)
    assert rows[-1]["actor_name"] == "Ana Testperson"               # who made the change that moved it
    # switched off (the suite's default), a broadcast schedules nothing
    monkeypatch.setenv("SPACECDF_REGISTER_AUTOSAMPLE", "0")
    assert pr.note_mutation(study, "element_updated") is False
    assert pr.note_mutation(study, "element_updated") is False and study not in pr._pending_samples
    monkeypatch.setenv("SPACECDF_REGISTER_AUTOSAMPLE", "1")
    assert pr.note_mutation(study, "team_changed") is False and pr.note_mutation(None, "element_updated") is False


async def test_a_baseline_marks_every_value_and_sets_the_status(client, study_obj, study):
    from spacecdf_server.db.gate_baseline_repo import save_baseline
    parts = await spacecraft(client, study)
    v = by_key(await reg(client, study))
    assert v["mass.cbe_kg"]["status"] == "working" and v["mass.cbe_kg"]["baseline"] is None
    b = await save_baseline(study, "srr", "c2o_3gate", "Dev Testperson", {}, {"gate": "srr"})
    v = by_key(await reg(client, study))
    assert v["mass.cbe_kg"]["status"] == "baselined" and v["mass.cbe_kg"]["baseline"]["gate"] == "srr"
    assert v["orbit.altitude_km"]["status"] == "baselined"
    assert v["aero.drag_area_m2"]["status"] == "working"            # unknown: nothing to baseline
    await unit(client, study, parts["eps"]["id"], "PCDU", "power", mass_kg=0.25)
    v = by_key(await reg(client, study))
    assert v["mass.cbe_kg"]["status"] == "working" and v["mass.cbe_kg"]["baseline"]["value"] == pytest.approx(0.5)
    assert v["orbit.altitude_km"]["status"] == "baselined"
    d = (await client.get(f"/api/studies/{study}/register/parameters/mass.cbe_kg")).json()
    assert [(x["gate"], x["baseline_id"], x["version"]) for x in d["baselines"]] == [("srr", b["id"], 1)]
    # each value names the baseline it came after: the phase it belongs to
    pts = d["history"]["series"][0]["points"]
    assert pts[0]["baseline"] is None and pts[1]["baseline"]["gate"] == "srr" and pts[1]["baseline"]["label"] == "SRR"
    assert d["values"][0]["baseline"]["baseline_id"] == b["id"] and d["values"][-1]["baseline"] is None
    assert [m["label"] for m in d["history"]["markers"]] == ["SRR"] and d["history"]["markers"][0]["kind"] == "gate"


async def test_backfill_from_saved_baselines(client, study_obj, study, db_factory):
    """A study that passed gates before the register existed: each saved baseline gives the mission
    values and the mass roll-up of its date."""
    from spacecdf_server.db.models import GateBaselineRow
    from spacecdf_server.services import parameter_register as pr
    parts = await spacecraft(client, study)
    from spacecdf_server.routers import elements as el_router
    els = [dict(e) for e in el_router._elements.values() if e["study_id"] == study]
    req = study_obj.requirements.model_dump(mode="json")
    old = {**req, "orbit": {**req["orbit"], "altitude_km": 450.0}}
    light = [dict(e, mass_kg=0.3) if e["id"] == parts["battery"]["id"] else e for e in els]
    async with db_factory() as s:
        s.add(GateBaselineRow(id="b-mdr", study_id=study, gate="mdr", profile="c2o_3gate", created_by="Dev Testperson",
                              created_at=datetime(2026, 9, 20, 15, 0), summary_json={},
                              snapshot_json={"gate": "mdr", "requirements_model": old, "elements": light}))
        s.add(GateBaselineRow(id="b-srr", study_id=study, gate="srr", profile="c2o_3gate", created_by="Dev Testperson",
                              created_at=datetime(2026, 10, 25, 15, 0), summary_json={},
                              snapshot_json={"gate": "srr", "requirements_model": req, "elements": els}))
        await s.commit()
    await reg(client, study)                                       # the first read back-fills, then samples
    h = (await client.get(f"/api/studies/{study}/register/history?keys=orbit.altitude_km,mass.cbe_kg,power.battery_capacity_wh")).json()
    s = {x["key"]: x["points"] for x in h["series"]}
    assert [(p["value"], p["cause"], p["ts"][:10]) for p in s["orbit.altitude_km"]] == \
        [(450.0, "backfill", "2026-09-20"), (500.0, "backfill", "2026-10-25")]
    assert [(round(p["value"], 3), p["cause"]) for p in s["mass.cbe_kg"]] == [(0.3, "backfill"), (0.5, "backfill")]
    assert [m["label"] for m in h["markers"]] == ["MDR", "SRR"]
    # what a baseline does not hold is not invented for the past: only today's value
    assert [p["cause"] for p in s["power.battery_capacity_wh"]] in (["initial"], [])
    assert by_key(await reg(client, study))["orbit.altitude_km"]["status"] == "baselined"
    assert (await pr.backfill(study))["samples"] == 0               # once only


# ─── the export ──────────────────────────────────────────────────────────────

async def test_export_is_versioned_and_for_the_team(client, study_obj, study):
    parts = await spacecraft(client, study)
    r = await client.get(f"/api/studies/{study}/register/export")
    assert r.status_code == 200, r.text
    doc = r.json()
    assert doc["schema"] == "c2o.register.mission_values/1" and doc["study"]["id"] == study
    assert datetime.fromisoformat(doc["exported_at"]).tzinfo is not None and doc["version"] >= 1
    m = doc["parameters"]["mass.cbe_kg"]
    assert m["value"] == pytest.approx(0.5) and m["unit"] == "kg" and m["status"] == "working"
    assert m["version"] == 1 and m["changed_at"] and m["name"]["fr"]
    unknown = doc["parameters"]["aero.drag_area_m2"]
    assert unknown["value"] is None and unknown["status"] == "unknown" and unknown["version"] == 0
    await unit(client, study, parts["eps"]["id"], "PCDU", "power", mass_kg=0.25)
    doc2 = (await client.get(f"/api/studies/{study}/register/export")).json()   # the export records what moved
    assert doc2["version"] > doc["version"] and doc2["parameters"]["mass.cbe_kg"]["version"] == 2
    assert doc2["parameters"]["orbit.altitude_km"]["version"] == 1
    r = await client.get(f"/api/studies/{study}/register/export?format=yaml&download=1")
    assert r.status_code == 200 and "attachment" in r.headers["content-disposition"]
    assert yaml.safe_load(r.text)["parameters"]["mass.cbe_kg"]["value"] == pytest.approx(0.75)
    # with seats, the file is for the study's team and the instructor
    await team(client, study)
    assert (await client.get(f"/api/studies/{study}/register/export", headers=OUTSIDER)).status_code == 403
    assert (await client.get(f"/api/studies/{study}/register/export", headers={})).status_code == 403
    assert (await client.get(f"/api/studies/{study}/register/export", headers=EVA)).status_code == 200
    assert (await client.get(f"/api/studies/{study}/register/export", headers=PROF)).status_code == 200
    r = await client.post(f"/api/studies/{study}/team/register/sample", headers=OUTSIDER, json={})
    assert r.status_code == 403
    r = await client.post(f"/api/studies/{study}/team/register/sample", headers=EVA, json={"slow": True})
    assert r.status_code == 200 and "recorded" in r.json()


def test_the_log_travels_with_the_project_file():
    from spacecdf_server.services import project_file as pf
    assert "register_samples" in pf.study_tables() and pf.unclassified_tables() == []
