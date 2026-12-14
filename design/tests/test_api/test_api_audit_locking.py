"""API audit 2026-12-14: one optimistic-locking rule on every write that takes a version.

* no version: the write applies (last writer wins);
* a stale version that asks for what is already so: 200 with the current object, nothing changes;
* a stale version that would change something: 409, ``detail.error == detail.code ==
  "version_conflict"`` (trades keep ``code: "stale"``), with your_version, current_version,
  current_state and a bilingual message;
* two requests with the same version at the same moment: one wins, the other is a conflict (the
  check and the change run under one per-object lock; before, both passed the check on elements).
"""
from __future__ import annotations

import asyncio

from tests.test_api.conftest import make_element, make_interface


def _assert_conflict(r, current_version: int) -> None:
    assert r.status_code == 409, r.text
    d = r.json()["detail"]
    assert d["error"] == "version_conflict"
    assert d["current_version"] == current_version
    assert "current_state" in d and set(d["message"]) == {"en", "fr"}


async def test_element_rule(client, study_obj, study):
    el = await make_element(client, study, "EPS", "subsystem", subsystem_domain="power")
    r = await client.patch(f"/api/elements/{el['id']}", json={"version": 1, "name": "Power"})
    assert r.status_code == 200 and r.json()["version"] == 2
    again = await client.patch(f"/api/elements/{el['id']}", json={"version": 1, "name": "Power"})
    assert again.status_code == 200 and again.json()["version"] == 2, "a repeat is not a conflict"
    stale = await client.patch(f"/api/elements/{el['id']}", json={"version": 1, "name": "Other"})
    _assert_conflict(stale, 2)
    assert stale.json()["detail"]["code"] == "version_conflict"   # BlocksPanel reads detail.code
    no_version = await client.patch(f"/api/elements/{el['id']}", json={"description": "Bus"})
    assert no_version.status_code == 200 and no_version.json()["version"] == 3


async def test_two_element_edits_with_one_version_do_not_both_win(client, study_obj, study):
    el = await make_element(client, study, "EPS", "subsystem", subsystem_domain="power")
    a, b = await asyncio.gather(
        client.patch(f"/api/elements/{el['id']}", json={"version": 1, "name": "From Ana"}),
        client.patch(f"/api/elements/{el['id']}", json={"version": 1, "name": "From Ben"}))
    assert sorted([a.status_code, b.status_code]) == [200, 409], (a.text, b.text)
    winner = a if a.status_code == 200 else b
    now = (await client.get(f"/api/elements/{el['id']}")).json()
    assert now["name"] == winner.json()["name"] and now["version"] == 2


async def test_interface_rule_and_bad_version(client, study_obj, study):
    a = await make_element(client, study, "EPS", "subsystem", subsystem_domain="power")
    b = await make_element(client, study, "OBC", "subsystem", subsystem_domain="obdh")
    i = await make_interface(client, study, a["id"], b["id"], "pwr", "power")
    v = i["version"]
    assert (await client.patch(f"/api/interfaces/{i['id']}", json={"version": v, "status": "accepted"})).status_code == 200
    again = await client.patch(f"/api/interfaces/{i['id']}", json={"version": v, "status": "accepted"})
    assert again.status_code == 200 and again.json()["version"] == v + 1
    _assert_conflict(await client.patch(f"/api/interfaces/{i['id']}", json={"version": v, "status": "rejected"}), v + 1)
    bad = await client.patch(f"/api/interfaces/{i['id']}", json={"version": "abc", "status": "rejected"})
    assert bad.status_code == 422 and bad.json()["detail"]["error"] == "bad_input"


async def test_refused_interface_patch_leaves_the_cache_as_it_was(client, study_obj, study):
    """Before, a patch with a good name and bad properties changed the cached name and then
    refused the request, so the cache and the database disagreed until the next restart."""
    from spacecdf_server.routers import elements
    a = await make_element(client, study, "EPS", "subsystem", subsystem_domain="power")
    b = await make_element(client, study, "OBC", "subsystem", subsystem_domain="obdh")
    i = await make_interface(client, study, a["id"], b["id"], "pwr", "power")
    r = await client.patch(f"/api/interfaces/{i['id']}", json={"name": "renamed", "properties": "oops"})
    assert r.status_code == 400
    assert elements._interfaces[i["id"]]["name"] == "pwr"
    r = await client.patch(f"/api/interfaces/{i['id']}", json={"name": {"en": "x"}})
    assert r.status_code == 422
    assert elements._interfaces[i["id"]]["name"] == "pwr"


async def test_function_and_exchange_item_rule(client, study_obj, study):
    fn = (await client.post(f"/api/functions/?study_id={study}", json={"name": "Provide power"})).json()
    assert (await client.patch(f"/api/functions/{fn['id']}", json={"version": fn["version"], "name": "Power"})).status_code == 200
    again = await client.patch(f"/api/functions/{fn['id']}", json={"version": fn["version"], "name": "Power"})
    assert again.status_code == 200
    _assert_conflict(await client.patch(f"/api/functions/{fn['id']}", json={"version": fn["version"], "name": "X"}),
                     fn["version"] + 1)
    assert (await client.patch(f"/api/functions/{fn['id']}", json={"description": "d"})).status_code == 200

    xi = (await client.post(f"/api/exchange-items/?study_id={study}", json={"name": "HK", "kind": "data"})).json()
    assert (await client.patch(f"/api/exchange-items/{xi['id']}", json={"version": 1, "name": "HK TM"})).status_code == 200
    assert (await client.patch(f"/api/exchange-items/{xi['id']}", json={"version": 1, "name": "HK TM"})).status_code == 200
    _assert_conflict(await client.patch(f"/api/exchange-items/{xi['id']}", json={"version": 1, "name": "Y"}), 2)


async def test_trade_rule_keeps_its_code(client, study_obj):
    sid = study_obj.id
    state = {"criteria": ["Mass", "Cost"], "options": ["A", "B"], "datum": 0, "scores": {"B": {"Mass": 1}}}
    assert (await client.put(f"/api/studies/{sid}/trades/pugh", json={"state": state, "version": 0})).status_code == 200
    again = await client.put(f"/api/studies/{sid}/trades/pugh", json={"state": state, "version": 0})
    assert again.status_code == 200 and again.json()["version"] == 1
    changed = {**state, "scores": {"B": {"Mass": -1}}}
    r = await client.put(f"/api/studies/{sid}/trades/pugh", json={"state": changed, "version": 0})
    _assert_conflict(r, 1)
    assert r.json()["detail"]["code"] == "stale" and r.json()["detail"]["current"]["version"] == 1


async def test_licensing_rule(client, study_obj):
    sid = study_obj.id
    url = f"/api/lifecycle/licensing/{sid}"
    first = await client.put(url, json={"notes": "Team North"})
    assert first.status_code == 200, first.text
    v = first.json()["version"]
    assert (await client.put(url, json={"notes": "Team South", "version": v})).status_code == 200
    again = await client.put(url, json={"notes": "Team South", "version": v})
    assert again.status_code == 200 and again.json()["version"] == v + 1
    _assert_conflict(await client.put(url, json={"notes": "Team East", "version": v}), v + 1)


async def test_cdr_row_rule(client, study_obj, study):
    assert (await client.post(f"/api/studies/{study}/cdr/propose", json={})).status_code == 200
    view = (await client.get(f"/api/studies/{study}/cdr")).json()
    kind, rows = next((k, rs) for k, rs in view["rows"].items() if rs)
    row = rows[0]
    url = f"/api/studies/{study}/cdr/{kind}/{row['id']}"
    v = row["version"]
    assert (await client.patch(url, json={"version": v, "status": "accepted"})).status_code == 200
    assert (await client.patch(url, json={"version": v, "status": "accepted"})).status_code == 200
    _assert_conflict(await client.patch(url, json={"version": v, "status": "rejected"}), v + 1)
