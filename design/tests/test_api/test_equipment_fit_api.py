"""Equipment picker: each KB part tried against the parts the study already holds (services/equipment_fit.py).
The status comes from the checks the design already runs (stack builder with the header pin check, interface
check); a part with a conflict can still be selected; a check with no data is never shown as a fit."""
from __future__ import annotations

import pytest

from spacecdf_server.services import equipment_fit as ef
from tests.test_api.test_seats_api import _seat_env, seat_study  # noqa: F401  (autouse seat reset)
from tests.test_api.test_stack_api import build


@pytest.fixture(autouse=True)
def _fresh_layouts():
    from spacecdf_server.routers import stack
    stack.reset_stack_cache()
    yield
    stack.reset_stack_cache()


async def fit(client, study, domain, **params):
    r = await client.get(f"/api/studies/{study}/equipment/{domain}/fit", params=params)
    assert r.status_code == 200, r.text
    return r.json()


async def test_statuses_reasons_and_modes(client, study_obj, study):
    els = await build(client, study)
    body = await fit(client, study, "aocs")
    items = body["items"]
    assert body["form_factor"] == "6U" and body["stack_checked"] and body["layout"] == "rule placement"
    assert "OBC" in body["against"] and len(items) > 20
    assert {i["status"] for i in items.values()} <= {"fits", "caution", "unknown", "conflict", "current"}
    # the parts already in the study
    assert items["rw-cubespace-cubewheel-medium"]["status"] == "current" and items["st-bct-nst"]["status"] == "current"
    # one star tracker chosen: another star tracker is tried in its place; no sun sensor chosen: one is added
    other = items["st-cubespace-cubestar"]
    assert other["mode"] == "replace" and other["replaces"]["id"] == els["Star tracker"]["id"]
    assert items["ss-gom-nanosense-fss"]["mode"] == "add" and items["ss-gom-nanosense-fss"]["replaces"] is None
    # a mechanical conflict found by the stack builder, with its reason in both languages
    bad = items["ss-hyperion-ss200"]
    assert bad["status"] == "conflict" and bad["reasons"][0]["check"] == "STACK-PROTR"
    assert "12.0 mm" in bad["reasons"][0]["en"] and bad["reasons"][0]["fr"]
    # no data bus in common with the computer is a caution, not a conflict
    mtq = items["mtq-zarm-mt0-1"]
    assert mtq["status"] == "caution" and mtq["reasons"][0]["check"] == "INTERFACE-BUS" and "OBC" in mtq["reasons"][0]["en"]
    for i in items.values():
        assert (i["status"] in ("fits", "current")) == (not i["reasons"])               # every non-fit says why
        worst = max((ef.ORDER[r["status"]] for r in i["reasons"]), default=0)
        assert i["status"] in ("current",) or ef.ORDER[i["status"]] == worst
    # forced modes
    added = (await fit(client, study, "aocs", mode="add"))["items"]["st-cubespace-cubestar"]
    assert added["mode"] == "add" and added["replaces"] is None


async def test_a_board_without_pin_data_is_unknown_never_a_fit(client, study_obj, study):
    await build(client, study)
    items = (await fit(client, study, "obc"))["items"]
    assert items["obc-isis-iobc"]["status"] == "current"
    for cid, i in items.items():
        pins = [r for r in i["reasons"] if r["check"] == "STACK-PC104"]
        if pins and all(r["status"] == "unknown" for r in pins):
            assert i["status"] != "fits", cid
            assert pins[0]["en"].startswith("Header pins not checked") and pins[0]["fr"].startswith("Broches du connecteur non vérifiées")
    assert any(any(r["check"] == "STACK-PC104" for r in i["reasons"]) for i in items.values())


async def test_reading_the_fit_changes_nothing_and_a_conflicting_part_can_still_be_added(client, study_obj, study):
    els = await build(client, study)
    from spacecdf_server.routers.elements import _elements
    import copy

    def snapshot():
        return copy.deepcopy(sorted((e for e in _elements.values() if e.get("study_id") == study), key=lambda e: e["id"]))
    before = snapshot()
    stack_before = (await client.get(f"/api/studies/{study}/stack")).json()
    await fit(client, study, "aocs")
    await fit(client, study, "power")
    assert snapshot() == before
    assert (await client.get(f"/api/studies/{study}/stack")).json()["version"] == stack_before["version"]
    sc = next(e for e in before if e["element_type"] == "system")
    assert els
    r = await client.post(f"/api/elements/?study_id={study}", json={
        "name": "SS200", "element_type": "component", "parent_id": sc["id"], "subsystem_domain": "aocs", "kb_component_id": "ss-hyperion-ss200"})
    assert r.status_code == 200, r.text                                              # the conflict does not block the choice
    r = await client.post(f"/api/studies/{study}/stack/auto-place", json={})
    checks = {c["id"]: c["status"] for c in r.json()["proposal"]["checks"]}
    assert checks["STACK-PROTR"] == "fail"                                           # and it shows where the design is checked
    assert (await fit(client, study, "aocs"))["items"]["ss-hyperion-ss200"]["status"] == "current"


async def test_unknown_domain_and_missing_study(client, study_obj, study):
    assert (await client.get(f"/api/studies/{study}/equipment/nope/fit")).status_code == 400
    assert (await client.get("/api/studies/no-such-study/equipment/aocs/fit")).status_code == 404


def test_compare_and_category_helpers():
    def check(cid, status):
        return {"id": cid, "status": status, "label": {"en": cid, "fr": cid}, "detail": {"en": "d", "fr": "d"}}
    base = {"checks": [check("A", "pass"), check("B", "warn"), check("C", "fail"), check("D", "pass")]}
    trial = {"checks": [check("A", "fail"), check("B", "warn"), check("C", "pass"), check("D", "not_evaluated"), check("E", "warn")]}
    worse, better = ef.compare(base, trial)
    assert [(w["check"], w["status"]) for w in worse] == [("A", "conflict"), ("D", "unknown"), ("E", "caution")]
    assert [b["check"] for b in better] == ["C"]
    assert ef.in_categories({"category": "obc"}, ["obcs"]) and ef.in_categories({"category": "battery"}, ["batteries"])
    assert ef.in_categories({"category": "harnesses"}, ["harnesses"]) and not ef.in_categories({"category": "obc"}, ["batteries"])
    assert not ef.in_categories({}, ["obcs"])


def test_supply_and_bus_rules_apply_only_where_they_mean_something():
    units = [{"id": "o", "name": "OBC", "role": "obc"}, {"id": "e", "name": "EPS", "role": "eps"}, {"id": "b", "name": "Battery", "role": "battery"}]
    kb = {"o": {"category": "obc", "interfaces": ["I2C", "UART"], "supply_voltage_v": 3.3},
          "e": {"category": "eps_board", "interfaces": ["I2C"], "output_rails_v": [3.3, 5.0]},
          "b": {"category": "battery", "voltage_v": 14.4}}
    # a battery is a source: its voltage is not compared with the power system's output rails
    assert ef.interface_reasons({"id": "x", "name": "Pack", "category": "battery", "voltage_v": 28.8}, units, kb, set()) == []
    # an antenna has no data bus to the computer
    assert ef.interface_reasons({"id": "x", "name": "Patch", "category": "antenna"}, units, kb, set()) == []
    # a radio with only RS-422 has no bus in common with this computer: a caution
    r = ef.interface_reasons({"id": "x", "name": "Radio", "category": "transponder", "interfaces": ["RS422"]}, units, kb, set())
    assert [(x["check"], x["status"]) for x in r] == [("INTERFACE-BUS", "caution")]
    # the part being replaced is not checked against
    assert ef.interface_reasons({"id": "x", "name": "Radio", "category": "transponder", "interfaces": ["RS422"]}, units, kb, {"o"}) == []
