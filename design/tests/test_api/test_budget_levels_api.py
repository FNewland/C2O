"""Where each budget kind applies (logic audit 2026-12-14; services/budget_levels.py).

Mass, power and volume belong to the space segment and below; cost is carried everywhere; data is
read end to end and the launch segment has none. A value stored at a level where its kind no
longer applies still opens, is listed as set aside and is removed only by a person's action."""
from __future__ import annotations

import pytest

from spacecdf_server.services import budget_levels as bl
from spacecdf_server.services import element_budget as eb


@pytest.fixture(autouse=True)
def _clean_allocation_cache():
    from spacecdf_server.routers import elements as el_router
    el_router._budget_allocations.clear()
    yield
    el_router._budget_allocations.clear()


async def _tree(client, study, architecture="single-leo"):
    out = (await client.post(f"/api/studies/{study}/product-tree/default",
                             json={"architecture": architecture, "mission_name": "LevelSat"})).json()
    els = (await client.get(f"/api/studies/{study}/elements")).json()
    by = {e["name"]: e for e in els}
    return out, els, by


async def test_mass_and_power_are_not_offered_at_mission_level(client, study_obj, study):
    out, els, by = await _tree(client, study)
    mission, space = out["mission_id"], by["Space Segment"]["id"]
    for kind in ("mass", "power"):
        b = (await client.get(f"/api/elements/{mission}/budget/{kind}")).json()
        assert b["applicable"] is False and b["lines"] == [] and b["allocation"] is None
        assert b["reason"]["en"] and b["reason"]["fr"]
        assert [s["element_id"] for s in b["applies_at"]] == [space]
        assert b["applicable_kinds"] == ["data", "cost"]
        r = await client.post(f"/api/elements/{mission}/allocations",
                              json={"budget_type": kind, "allocation_value": 6.0})
        assert r.status_code == 422 and r.json()["detail"]["code"] == "budget_not_applicable"
    # the same kinds are offered from the space segment down
    b = (await client.get(f"/api/elements/{space}/budget/mass")).json()
    assert b["applicable"] is True and b["sum_nominal"] > 0
    assert (await client.post(f"/api/elements/{space}/allocations",
                              json={"budget_type": "mass", "allocation_value": 6.0})).status_code == 200
    # cost stays at mission level and adds every segment
    c = (await client.get(f"/api/elements/{mission}/budget/cost")).json()
    assert c["applicable"] is True and len(c["lines"]) == 5
    assert (await client.post(f"/api/elements/{mission}/allocations",
                              json={"budget_type": "cost", "allocation_value": 500.0})).status_code == 200


async def test_ground_and_launch_segments(client, study_obj, study):
    _, els, by = await _tree(client, study)
    gs, launch = by["Ground Station"]["id"], by["Launch Segment"]["id"]
    assert (await client.get(f"/api/elements/{gs}/budget/mass")).json()["applicable"] is False
    assert (await client.get(f"/api/elements/{gs}/budget/data")).json()["applicable"] is True
    assert (await client.get(f"/api/elements/{launch}/budget/data")).json()["applicable"] is False
    assert (await client.get(f"/api/elements/{launch}/budget/cost")).json()["applicable"] is True
    r = await client.post(f"/api/elements/{gs}/allocations", json={"budget_type": "power", "allocation_value": 50})
    assert r.status_code == 422


async def test_launch_hardware_is_not_spacecraft_mass(client, study_obj, study):
    """A deployer modelled under the launch segment does not enter the spacecraft roll-up."""
    _, els, by = await _tree(client, study)
    before = (await client.get(f"/api/studies/{study}/rollup")).json()["mass"]["cbe_kg"]
    r = await client.post(f"/api/elements/?study_id={study}", json={
        "name": "Deployer", "element_type": "system", "parent_id": by["Launch Segment"]["id"], "mass_kg": 2.0})
    assert r.status_code in (200, 201), r.text
    after = (await client.get(f"/api/studies/{study}/rollup")).json()["mass"]["cbe_kg"]
    assert after == pytest.approx(before)


async def test_data_total_at_mission_level_is_the_data_produced_on_board(client, study_obj, study):
    out, els, by = await _tree(client, study)
    await client.post(f"/api/elements/?study_id={study}", json={
        "name": "Baseband unit", "element_type": "subsystem", "parent_id": by["Ground Station"]["id"],
        "performance": {"data_rate_mbps": 5.0}})
    space = (await client.get(f"/api/elements/{by['Space Segment']['id']}/budget/data")).json()
    b = (await client.get(f"/api/elements/{out['mission_id']}/budget/data")).json()
    flags = {ln["name"]: ln["counts_in_total"] for ln in b["lines"]}
    assert flags["Space Segment"] is True and flags["Ground Segment"] is False
    assert "Launch Segment" not in flags
    ground = next(ln for ln in b["lines"] if ln["name"] == "Ground Segment")
    assert ground["nominal"] == pytest.approx(5.0)
    assert b["sum_nominal"] == pytest.approx(space["sum_nominal"])      # the 5 Mbit/s is not added again


async def test_a_value_stored_before_the_rule_is_set_aside_then_moved(client, study_obj, study):
    out, els, by = await _tree(client, study)
    mission, space = out["mission_id"], by["Space Segment"]["id"]
    # what an earlier version stored: a mass allocation on the mission root
    from spacecdf_server.db.element_repo import db_upsert_budget_allocation
    from spacecdf_server.routers import elements as el_router
    old = {"element_id": mission, "study_id": study, "budget_type": "mass", "allocation_value": 6.0,
           "unit": "kg", "source": "requirement", "rationale": "3U limit"}
    el_router._budget_allocations.append(old)
    await db_upsert_budget_allocation(old)

    listed = (await client.get(f"/api/studies/{study}/allocations")).json()
    assert [(a["element_id"], a["allocation_value"], a["applicable"]) for a in listed] == [(mission, 6.0, False)]
    b = (await client.get(f"/api/elements/{mission}/budget/mass")).json()
    assert b["allocation"] is None                       # compared with nothing
    assert b["set_aside"]["value"] == 6.0 and b["set_aside"]["move_to"]["element_id"] == space
    # it is in the project file, so a saved study opens with it
    proj = await client.get(f"/api/studies/{study}/export")
    assert proj.status_code == 200, proj.text
    saved = proj.json()["tables"]["budget_allocations"]
    assert [(a["element_id"], a["budget_type"], a["allocation_value"]) for a in saved] == [(mission, "mass", 6.0)]

    r = await client.post(f"/api/elements/{mission}/allocations/mass/move", json={"to_element_id": space})
    assert r.status_code == 200, r.text
    listed = (await client.get(f"/api/studies/{study}/allocations")).json()
    assert [(a["element_id"], a["allocation_value"], a["applicable"]) for a in listed] == [(space, 6.0, True)]
    assert "moved from" in listed[0]["rationale"] and "3U limit" in listed[0]["rationale"]
    assert (await client.get(f"/api/elements/{space}/budget/mass")).json()["allocation"] == 6.0
    # a second move onto an element that already holds one overwrites nothing
    el_router._budget_allocations.append({**old, "allocation_value": 9.0})
    r = await client.post(f"/api/elements/{mission}/allocations/mass/move", json={"to_element_id": space})
    assert r.status_code == 409 and r.json()["detail"]["code"] == "target_has_allocation"
    r = await client.delete(f"/api/elements/{mission}/allocations/mass")
    assert r.status_code == 200 and r.json()["removed"]["allocation_value"] == 9.0


async def test_allocation_value_must_be_a_finite_non_negative_number(client, study_obj, study):
    _, els, by = await _tree(client, study)
    space = by["Space Segment"]["id"]
    r = await client.post(f"/api/elements/{space}/allocations", json={"budget_type": "mass", "allocation_value": -1})
    assert r.status_code == 422 and r.json()["detail"]["code"] == "allocation_value"
    r = await client.post(f"/api/elements/{space}/allocations", json={"budget_type": "banana", "allocation_value": 1})
    assert r.status_code == 422 and r.json()["detail"]["code"] == "budget_type"


# ───────────────────────────────────────────────────────── the roll-up itself (pure)

def _els(*rows):
    return {r["id"]: {"quantity": 1, "study_id": "s", **r} for r in rows}


def _one(elements, element_id, kind, allocations=()):
    return eb.compute(element_id, kind, elements, list(allocations),
                      maturity=lambda e, resource="mass": {"percent": 10.0, "category": "C"})


def test_subsystem_estimate_stands_until_something_below_carries_a_value():
    els = _els(
        {"id": "sc", "element_type": "system", "segment": "space"},
        {"id": "eps", "element_type": "subsystem", "parent_id": "sc", "mass_kg": 1.0},
        {"id": "bat", "element_type": "component", "parent_id": "eps"},                 # no mass yet
        {"id": "mode", "element_type": "mode", "parent_id": "sc"},
    )
    b = _one(els, "sc", "mass")
    assert [ln["name"] if "name" in ln else ln["element_id"] for ln in b["lines"]] == [""]   # the mode is no line
    assert b["sum_nominal"] == 1.0 and b["sum_with_margin"] == pytest.approx(1.1)
    els["bat"]["mass_kg"] = 0.3                                  # now the equipment carries the value
    b = _one(els, "sc", "mass")
    assert b["sum_nominal"] == pytest.approx(0.3)


def test_quantities_multiply_down_the_tree_and_a_spacecraft_line_shows_one_and_all():
    els = _els(
        {"id": "seg", "element_type": "segment", "segment": "space"},
        {"id": "sc", "element_type": "system", "segment": "space", "parent_id": "seg", "quantity": 3},
        {"id": "eps", "element_type": "subsystem", "parent_id": "sc", "quantity": 2},
        {"id": "cell", "element_type": "component", "parent_id": "eps", "mass_kg": 0.05, "quantity": 4},
    )
    seg = _one(els, "seg", "mass", [{"element_id": "sc", "budget_type": "mass", "allocation_value": 1.8}])
    (line,) = seg["lines"]
    assert line["per_unit"] == pytest.approx(0.4)        # one spacecraft: 2 packs × 4 cells × 0.05 kg
    assert line["nominal"] == pytest.approx(1.2)         # the three spacecraft
    assert line["allocation_per_unit"] == pytest.approx(0.6)
    sc = _one(els, "sc", "mass", [{"element_id": "sc", "budget_type": "mass", "allocation_value": 1.8}])
    assert sc["sum_nominal"] == pytest.approx(0.4) and sc["allocation_per_spacecraft"] == pytest.approx(0.6)
    assert sc["margin_pct"] == pytest.approx((0.6 - 0.44) / 0.6 * 100, abs=0.1)
    # a subsystem inside the constellation: its allocation is per spacecraft in both views
    sub_alloc = [{"element_id": "eps", "budget_type": "mass", "allocation_value": 0.5}]
    assert _one(els, "sc", "mass", sub_alloc)["lines"][0]["allocation"] == 0.5
    assert _one(els, "eps", "mass", sub_alloc)["allocation_per_spacecraft"] == pytest.approx(0.25)   # two packs


def test_power_duty_cycle_is_quoted_only_where_it_was_applied():
    els = _els(
        {"id": "sc", "element_type": "system", "segment": "space"},
        {"id": "pay", "element_type": "subsystem", "parent_id": "sc", "performance": {"duty_cycle": 0.05}},
        {"id": "cam", "element_type": "component", "parent_id": "pay", "power_avg_w": 4.0, "power_peak_w": 6.0},
        {"id": "htr", "element_type": "subsystem", "parent_id": "sc", "power_avg_w": 2.0,
         "performance": {"duty_cycle": 0.1}},
    )
    b = _one(els, "sc", "power")
    pay, htr = b["lines"]
    assert pay["nominal"] == 4.0 and pay["duty_cycle"] is None and pay["power_peak_w"] == 6.0
    assert htr["nominal"] == pytest.approx(0.2) and htr["duty_cycle"] == 0.1 and htr["power_peak_w"] == 2.0
    assert b["unit"] == "W" and b["total_avg_power"] == pytest.approx(4.2) and b["total_peak_power"] == 8.0


def test_data_carries_no_hardware_maturity_margin_and_uses_the_study_orbit():
    els = _els(
        {"id": "sc", "element_type": "system", "segment": "space"},
        {"id": "cam", "element_type": "subsystem", "parent_id": "sc", "performance": {"data_rate_mbps": 2.0}},
    )
    b = eb.compute("sc", "data", els, [], maturity=lambda e, resource="mass": {"percent": 20.0, "category": "D"},
                   altitude_km=500.0)
    (line,) = b["lines"]
    assert line["with_margin"] == line["nominal"] == 2.0 and line["margin_pct"] == 0.0
    assert b["orbit_period_min"] == pytest.approx(94.6, abs=0.1) and b["orbit_period_source"] == "study orbit"
    assert line["volume_per_orbit_mb"] == pytest.approx(2.0 * b["orbit_period_min"] * 60 / 8, rel=1e-3)


def test_rule_table():
    idx = _els(
        {"id": "m", "element_type": "mission"},
        {"id": "sp", "element_type": "segment", "segment": "space", "parent_id": "m"},
        {"id": "sc", "element_type": "system", "segment": "space", "parent_id": "sp"},
        {"id": "gr", "element_type": "segment", "segment": "ground", "parent_id": "m"},
        {"id": "gs", "element_type": "system", "segment": "space", "parent_id": "gr"},   # default column value
        {"id": "la", "element_type": "segment", "segment": "launch", "parent_id": "m"},
        {"id": "us", "element_type": "segment", "segment": "user", "parent_id": "m"},
    )
    table = {k: [e for e in ("m", "sp", "sc", "gr", "gs", "la", "us") if bl.applies(k, idx[e], idx)]
             for k in ("mass", "power", "volume", "data", "cost")}
    assert table["mass"] == table["power"] == table["volume"] == ["sp", "sc"]
    assert table["data"] == ["m", "sp", "sc", "gr", "gs", "us"]
    assert table["cost"] == ["m", "sp", "sc", "gr", "gs", "la", "us"]
    # an older study whose root is the spacecraft itself keeps its mass budget
    legacy = _els({"id": "sc", "element_type": "system", "segment": "space"})
    assert bl.applies("mass", legacy["sc"], legacy)


def test_study_rollup_counts_the_quantity_of_the_subsystem_above_a_unit():
    """Two battery packs of four cells are eight cells in the spacecraft mass (was four)."""
    from spacecdf_server.services import rollup
    els = [
        {"id": "sc", "element_type": "system", "segment": "space", "quantity": 3},
        {"id": "eps", "element_type": "subsystem", "parent_id": "sc", "quantity": 2},
        {"id": "cell", "element_type": "component", "parent_id": "eps", "mass_kg": 0.05, "quantity": 4,
         "performance": {"maturity_category": "A"}},
    ]
    ru = rollup.rollup_elements(els, gate="pdr")
    assert ru.mass.cbe_kg == pytest.approx(0.4)          # per spacecraft: the constellation is not multiplied in
    assert ru.mass.units[0]["quantity"] == 8


async def test_ground_equipment_is_not_held_to_spacecraft_interface_rules(client, study_obj, study):
    """Equipment under a ground station inherits the ground segment: no power link to an EPS, no
    mount on the spacecraft structure and no thermal path are asked of it."""
    _, els, by = await _tree(client, study)
    gs = by["Ground Station"]["id"]
    r = await client.post(f"/api/elements/?study_id={study}", json={
        "name": "Ground radio", "element_type": "subsystem", "parent_id": gs, "power_avg_w": 40.0})
    assert r.status_code in (200, 201), r.text
    rd = (await client.get(f"/api/studies/{study}/readiness", params={"level": 2, "element_id": gs})).json()
    item = next((i for i in rd["items"] if i["id"] == "interfaces_defined"), None)
    assert item is None or "Ground radio" not in item["detail"]["en"], item


def test_an_older_tree_without_segments_holds_its_budgets_on_the_spacecraft():
    """Mission -> spacecraft with no segment between: the mission still has no mass budget and the
    spacecraft is where it starts (the panel's "Open ..." and the logbook prefill go there)."""
    idx = _els(
        {"id": "m", "element_type": "mission"},
        {"id": "sc", "element_type": "system", "segment": "space", "parent_id": "m"},
        {"id": "rw", "element_type": "component", "segment": "space", "parent_id": "sc", "mass_kg": 0.4},
        {"id": "gs", "element_type": "system", "segment": "ground", "parent_id": "m"},
    )
    assert not bl.applies("mass", idx["m"], idx)
    assert [e["id"] for e in bl.space_segments(idx, "s")] == ["sc"]
    b = _one(idx, "m", "mass")
    assert b["applicable"] is False and [r["element_id"] for r in b["space_roots"]] == ["sc"]
    assert _one(idx, "sc", "mass")["sum_nominal"] == pytest.approx(0.4)
