"""Which activity tabs are offered where (owner ruling 2026-12-14, logic audit P7;
services/tab_levels.py). One table on the server; the frontend reads it. Guided tasks, the seats'
opening views, the readiness items and the gates' Fix targets agree with it."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from spacecdf_server.services import tab_levels as tl

DESIGN = Path(__file__).resolve().parents[2]
SPACECRAFT_ONLY = {"spacecraft", "modes", "electrical", "data", "tmtc", "fdir", "aocs"}


def test_the_table_is_the_one_the_owner_approved():
    every = set(tl.TABS)
    assert len(tl.TABS) == 19 and tl.TABLE["space"] == every
    assert tl.TABLE["mission"] == {"blocks", "budget", "requirements", "functions", "interfaces", "ops", "trace",
                                   "decide", "analyses", "licensing", "diagrams"}
    assert tl.TABLE["ground"] == {"blocks", "budget", "requirements", "interfaces", "icd", "ops", "decide", "analyses",
                                  "licensing", "diagrams"}
    assert tl.TABLE["launch"] == {"blocks", "budget", "requirements", "interfaces", "icd", "decide", "licensing"}
    assert tl.TABLE["user"] == tl.TABLE["operations"] == {"blocks", "budget", "requirements", "interfaces", "ops", "trace"}
    # FDIR, AOCS modes, Electrical and the other spacecraft tabs are offered nowhere outside the space segment
    for place in ("mission", "ground", "launch", "user", "operations"):
        assert not (tl.TABLE[place] & SPACECRAFT_ONLY)
    # every reason exists in both languages for every tab that is not offered somewhere
    mission = {"id": "m", "element_type": "mission", "parent_id": None}
    gs = {"id": "g", "element_type": "system", "segment": "ground", "parent_id": "m"}
    idx = {"m": mission, "g": gs}
    for el in (mission, gs):
        for tab in tl.TABS:
            if not tl.applies(tab, el, idx):
                r = tl.reason(tab, el, idx)
                assert len(r["en"]) > 30 and len(r["fr"]) > 30 and " :" not in r["fr"] and " ;" not in r["fr"]
    assert "| FDIR | no | yes | no | no | no | no |" in tl.markdown_table()


async def _tree(client, study):
    await client.post(f"/api/studies/{study}/product-tree/default", json={"architecture": "single-leo", "mission_name": "TabSat"})
    els = (await client.get(f"/api/studies/{study}/elements")).json()
    return {e["name"]: e for e in els}, els


async def test_tabs_by_level_and_segment(client, study_obj, study):
    by, els = await _tree(client, study)
    sc = next(e for e in els if e["element_type"] == "system" and e["segment"] == "space")
    sub = next(e for e in els if e["element_type"] == "subsystem")

    async def view(eid=None):
        r = await client.get(f"/api/studies/{study}/tab-levels", params={"element_id": eid} if eid else None)
        assert r.status_code == 200, r.text
        return r.json()

    m = await view()
    assert m["place"] == "mission" and "fdir" not in m["applicable_tabs"] and "trace" in m["applicable_tabs"]
    fdir = next(t for t in m["tabs"] if t["id"] == "fdir")
    assert fdir["applicable"] is False and fdir["reason"]["en"] and fdir["reason"]["fr"]
    assert fdir["open_at"]["element_id"] == sc["id"] and fdir["open_at"]["path"][-1]["id"] == sc["id"]
    assert fdir["open_at"]["path"][0]["type"] == "mission"

    for el in (by["Space Segment"], sc, sub):
        v = await view(el["id"])
        assert v["place"] == "space" and v["applicable_tabs"] == list(tl.TABS)
        assert all(t["applicable"] for t in v["tabs"])

    g = await view(by["Ground Station"]["id"])
    assert g["place"] == "ground"
    for tab in ("fdir", "aocs", "electrical", "modes", "tmtc", "data", "spacecraft", "functions", "trace"):
        row = next(t for t in g["tabs"] if t["id"] == tab)
        assert row["applicable"] is False and row["reason"]["fr"], tab
    assert {"icd", "ops", "analyses", "licensing"} <= set(g["applicable_tabs"])
    # a tab offered at mission level is opened there; a spacecraft tab on the spacecraft
    assert next(t for t in g["tabs"] if t["id"] == "trace")["open_at"]["element_id"] is None
    assert next(t for t in g["tabs"] if t["id"] == "fdir")["open_at"]["element_id"] == sc["id"]

    launch = await view(by["Launch Segment"]["id"])
    assert launch["applicable_tabs"] == ["blocks", "budget", "requirements", "interfaces", "icd", "decide", "licensing"]
    assert (await client.get(f"/api/studies/{study}/tab-levels", params={"element_id": "nope"})).status_code == 404
    table = (await client.get("/api/tab-levels")).json()
    assert [p["id"] for p in table["places"]] == list(tl.PLACES)


async def test_nothing_is_deleted_or_refused_where_a_tab_is_not_offered(client, study_obj, study):
    """Data recorded on an element before the rule stays readable through the API: the table
    says what the workbench offers, it refuses and deletes nothing."""
    by, els = await _tree(client, study)
    gs = by["Ground Station"]["id"]
    r = await client.post("/api/requirements/", json={"id": "GS-1", "study_id": study, "level": "system",
                                                      "element_id": gs, "text": "The station shall track the spacecraft."})
    assert r.status_code == 200
    before = len((await client.get(f"/api/studies/{study}/elements")).json())
    await client.get(f"/api/studies/{study}/tab-levels", params={"element_id": gs})
    assert len((await client.get(f"/api/studies/{study}/elements")).json()) == before
    from spacecdf_server.routers.requirements import study_requirements
    assert any(x.get("element_id") == gs for x in study_requirements(study))


async def test_readiness_items_name_tabs_offered_everywhere_and_p13(client, study_obj, study):
    by, els = await _tree(client, study)
    sc = next(e for e in els if e["element_type"] == "system" and e["segment"] == "space")
    for eid in (None, by["Ground Segment"]["id"], sc["id"]):
        r = (await client.get(f"/api/studies/{study}/readiness", params={"element_id": eid} if eid else None)).json()
        el = next((e for e in els if e["id"] == eid), None)
        for it in r["items"]:
            assert tl.applies(it["tab"], el, {e["id"]: e for e in els}), (it["id"], it["tab"])

    # P13: one subsystem with a requirement does not make "Requirements defined" pass
    subs = [e for e in els if e.get("parent_id") == sc["id"] and e["element_type"] == "subsystem"]

    async def item():
        r = (await client.get(f"/api/studies/{study}/readiness", params={"element_id": sc["id"]})).json()
        return next(i for i in r["items"] if i["id"] == "requirements_defined")
    assert (await item())["ok"] is False
    await client.post("/api/requirements/", json={"id": "R-0", "study_id": study, "level": "subsystem",
                                                  "element_id": subs[0]["id"], "text": "The subsystem shall work."})
    it = await item()
    assert it["ok"] is False and it["counts"]["missing"] == len([s for s in subs if s.get("in_scope") is not False]) - 1
    for k, s in enumerate(subs[1:], 1):
        await client.post("/api/requirements/", json={"id": f"R-{k}", "study_id": study, "level": "subsystem",
                                                      "element_id": s["id"], "text": "The subsystem shall work."})
    assert (await item())["ok"] is True


def test_seat_opening_views_and_gate_fix_targets_agree_with_the_table():
    seats = yaml.safe_load((DESIGN / "configs" / "seats.yaml").read_text(encoding="utf-8"))["seats"]
    for s in seats:
        first = s["sees_first"]
        place = "mission" if first["view"] in ("top", "vv") else "space"
        assert first["panel"] in tl.TABLE[place], (s["id"], first)
        assert set(s["tabs"]) <= set(tl.TABS), s["id"]
        assert first["panel"] in s["tabs"], s["id"]
    gates = (DESIGN / "configs" / "gate_exit_criteria.yaml").read_text(encoding="utf-8")
    fixes = {line.split("fix:", 1)[1].strip().strip('"') for line in gates.splitlines() if line.strip().startswith("fix:")}
    for fix in fixes:
        if fix.startswith("vv:"):
            continue
        assert fix in tl.TABLE["space"], fix          # every Fix target has a place: the spacecraft
        idx = {"m": {"id": "m", "element_type": "mission", "parent_id": None, "study_id": "s"},
               "sc": {"id": "sc", "element_type": "system", "segment": "space", "parent_id": "m", "study_id": "s"}}
        where = tl.open_at(fix, idx, "s")
        assert where is not None and where["element_id"] in (None, "sc")


def test_the_seat_focus_text_names_only_what_the_tool_has():
    """P8: no payload sizing, imager catalogue, pointing budget or delta-v budget in the tool."""
    text = (DESIGN / "configs" / "seats.yaml").read_text(encoding="utf-8")
    for gone in ("Payload sizing", "imager catalogue", "Pointing budget, actuator sizing", "ΔV budget, propellant",
                 "eclipse and visibility, ConOps, debris", "catalogue d’imageurs", "Bilan de ΔV"):
        assert gone not in text, gone
    seats = {s["id"]: s for s in yaml.safe_load(text)["seats"]}
    assert seats["payload_lead"]["sees_first"]["panel"] == "blocks"
    assert "Licensing" in seats["propulsion_engineer"]["sees_first"]["focus"]["en"]
    assert "Licences" in seats["propulsion_engineer"]["sees_first"]["focus"]["fr"]


def _node_tasks():
    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")
    src = DESIGN / "frontend" / "src" / "guide" / "tasks.ts"
    code = (f"import * as tasks from {json.dumps(str(src))};"
            "console.log(JSON.stringify(tasks.TASKS.map(t => [t.id, t.open, t.tabs, t.roles, t.with])))")
    proc = subprocess.run([node, "--experimental-strip-types", "--no-warnings", "--input-type=module", "-e", code],
                          capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def test_every_guided_task_opens_tabs_that_are_offered_where_it_opens():
    bad = []
    for tid, op, tabs, _roles, _with in _node_tasks():
        if op["level"] == 4:
            continue
        place = op.get("segment") or ("mission" if op["level"] == 0 else "space")
        miss = [t for t in [op["panel"], *tabs] if t not in tl.TABLE[place]]
        if miss:
            bad.append((tid, place, miss))
    assert not bad, bad


def test_licensing_tasks_are_owned_by_roles_the_server_lets_write():
    """P9: the licensing record is written by the Team leader and Comms (Propulsion for the
    disposal part); the roles that contribute are in ``with``."""
    from spacecdf_server.routers.licensing import PARTIAL_SEATS, WRITE_SEATS
    may = set(WRITE_SEATS) | set(PARTIAL_SEATS)
    tasks = {t[0]: t for t in _node_tasks()}
    for tid in ("w3.lic.spectrum", "w3.lic.remote", "w4.lic.debris", "w4.lic.launch", "w4.lic.export"):
        _id, op, _tabs, roles, with_ = tasks[tid]
        assert op["panel"] == "licensing"
        assert set(roles) <= may, (tid, roles)
    assert "payload_lead" in tasks["w3.lic.remote"][4] and "mission_analyst" in tasks["w4.lic.debris"][4]
    assert "structures_engineer" in tasks["w4.lic.launch"][4] and "systems_engineer" in tasks["w4.lic.export"][4]
