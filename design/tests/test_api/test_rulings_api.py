"""Owner rulings of 14 December 2026 on the server (API audit N3, N4, N10; logic audit P5, P10;
the plain bugs carried over from the UI and API audits).

* a project file holds no sign-in address, and an import stores none this server did not hold;
* a write that does not reach the database fails the request with 503 ``database_write_failed``
  and leaves the cache in step with the database; without its database the server refuses to start;
* Budget › Data carries the daily closure in MB per day;
* a stack with failed fit checks is approved only with a recorded waiver.

Every person here is invented (``example.org``)."""
from __future__ import annotations

import json

import pytest

from tests.test_api.test_stack_api import build as build_stack


def iap(email: str, name: str) -> dict:
    return {"X-Goog-Authenticated-User-Email": f"accounts.google.com:{email}", "X-C2O-Name": name}


ANA = iap("ana.testperson@example.org", "Ana Testperson")
BEN = iap("ben.testperson@example.org", "Ben Testperson")
CLEO = iap("cleo.testperson@example.org", "Cleo Testperson")


@pytest.fixture(autouse=True)
def _fresh(monkeypatch, tmp_path):
    from spacecdf_server.routers import elements as el_router
    from spacecdf_server.routers import stack
    from spacecdf_server.seats import store as seat_store
    monkeypatch.setenv("SMO_LOGBOOK_DIR", str(tmp_path / "logbook"))
    monkeypatch.delenv("SPACECDF_MEMORY_ONLY", raising=False)
    el_router._budget_allocations.clear()
    stack.reset_stack_cache()
    seat_store._team.clear()
    seat_store._loaded.clear()
    yield
    el_router._budget_allocations.clear()
    stack.reset_stack_cache()
    seat_store._team.clear()
    seat_store._loaded.clear()


async def _seated_study(client, study):
    await client.post(f"/api/studies/{study}/product-tree/default", json={"architecture": "single-leo", "mission_name": "PrivSat"})
    r = await client.post(f"/api/studies/{study}/team/preset", json={"team_size": "9"}, headers=ANA)
    assert r.status_code == 200, r.text
    for who, seat in ((ANA, "team_leader"), (BEN, "power_engineer")):
        r = await client.post(f"/api/studies/{study}/team/claim", json={"seats": [seat]}, headers=who)
        assert r.status_code == 200, r.text
    els = (await client.get(f"/api/studies/{study}/elements")).json()
    return {e["name"]: e for e in els}


# ── A: no sign-in address in a project file ───────────────────────────────────────

async def test_an_exported_project_file_holds_no_address(client, study_obj, study):
    by = await _seated_study(client, study)
    eps = next(e for e in by.values() if e.get("subsystem_domain") == "power" and e["element_type"] == "subsystem")
    r = await client.patch(f"/api/elements/{eps['id']}", json={"version": eps["version"], "mass_kg": 0.9}, headers=BEN)
    assert r.status_code == 200, r.text
    # the address is in the stored team document (that is how a person is known behind the proxy)
    team = (await client.get(f"/api/studies/{study}/team", headers=ANA)).json()
    assert "ana.testperson@example.org" in json.dumps(team)

    r = await client.get(f"/api/studies/{study}/export", headers=ANA)
    assert r.status_code == 200
    text = r.text
    assert "@" not in text, text[max(0, text.index("@") - 80): text.index("@") + 40]
    doc = r.json()
    assert doc["privacy"]["addresses"] == "removed" and doc["privacy"]["people"] >= 2
    blob = json.dumps(doc["tables"]["study_teams"])
    assert "name:ana-testperson" in blob and "Ana Testperson" in blob and "iap:" not in blob
    state = doc["tables"]["study_teams"][0]["state_json"]
    state = json.loads(state) if isinstance(state, str) else state
    for entry in (state.get("roster") or {}).values():
        assert entry.get("email", "") == "" and entry.get("verified") in (False, None)
    # the same placeholder names the person in the seat events as in the roster
    assert "name:ben-testperson" in json.dumps(doc["tables"].get("seat_events", []))


async def test_import_on_the_same_server_binds_people_it_already_knows(client, study_obj, study):
    await _seated_study(client, study)
    doc = (await client.get(f"/api/studies/{study}/export", headers=ANA)).json()
    r = await client.post("/api/studies/import", json=doc, headers=ANA)
    assert r.status_code == 200, r.text
    res = r.json()
    assert res["privacy"]["addresses_removed"] == 0 and res["privacy"]["people_bound"] >= 2
    team = (await client.get(f"/api/studies/{res['id']}/team", headers=ANA)).json()
    blob = json.dumps(team)
    # Ana and Ben are known to this server: they hold their roles in the copy under their own ids
    assert "iap:ana.testperson@example.org" in blob and "iap:ben.testperson@example.org" in blob
    assert "name:ana-testperson" not in blob


async def test_an_older_file_with_addresses_imports_and_unknown_addresses_are_not_stored(client, study_obj, study):
    from spacecdf_server.services import project_file as pf
    from spacecdf_server.services import project_privacy as pp
    await _seated_study(client, study)
    # an older server wrote the file with the addresses in it: rebuild that from the stored rows
    raw = {"format": pf.FORMAT, "version": pf.VERSION, "study": {"id": study, "name": "PrivSat"},
           "tables": {n: [pf._enc(r) for r in rs] for n, rs in (await pf.collect_rows(study)).items()},
           "globals": {}, "files": {}, "logbook": [], "state": {}}
    assert "ben.testperson@example.org" in json.dumps(raw)
    # a person this server has never held: a stranger's address in the roster and in a free text
    text = json.dumps(raw).replace("ben.testperson@example.org", "dora.testperson@example.net")
    raw = json.loads(text)
    known = await pp.known_people()
    assert "iap:ana.testperson@example.org" in known and "iap:dora.testperson@example.net" not in known

    r = await client.post("/api/studies/import", json=raw, headers=CLEO)
    assert r.status_code == 200, r.text
    res = r.json()
    assert res["privacy"]["addresses_kept"] >= 1 and res["privacy"]["addresses_removed"] == 1
    assert any("left out" in w for w in res["warnings"])
    stored = json.dumps({n: [pf._enc(x) for x in rs] for n, rs in (await pf.collect_rows(res["id"])).items()}, default=str)
    assert "dora.testperson@example.net" not in stored and "@example.net" not in stored
    assert "iap:ana.testperson@example.org" in stored          # held here already: kept as it was
    assert "Ben Testperson" in stored                          # the name stays on the roster


def test_scrub_is_a_pure_function_and_keeps_text_that_is_not_an_address():
    from spacecdf_server.services import project_privacy as pp
    doc = {"tables": {"study_teams": [{"state_json": {
        "roster": {"iap:eve.testperson@example.org": {"id": "iap:eve.testperson@example.org", "name": "Eve Testperson",
                                                      "verified": True, "email": "eve.testperson@example.org"}},
        "holdings": {"power_engineer": [{"person_id": "iap:eve.testperson@example.org", "name": "Eve Testperson"}]},
        "active": {"iap:eve.testperson@example.org": "power_engineer"}}}],
        "requirements": [{"text": "The bus shall supply 5 W @ 3.3 V.", "note": "write to eve.testperson@example.org"}],
        "licensing_records": [{"data_json": {"contact_email": "licensing@example.net",
                                             "duty": [{"name": "Duty officer", "email": "ops@example.net"}]}}],
        "gate_log": [{"by": "eve.testperson@example.org"}, {"by": "zed.testperson@example.org"}]}}
    out = pp.scrub_export(doc)
    blob = json.dumps(out, ensure_ascii=False)
    assert "example.org" not in blob            # no sign-in address is left, wherever it stood
    # an address typed as study content (a licence application's contact) is mission data and stays
    lic = out["tables"]["licensing_records"][0]["data_json"]
    assert lic["contact_email"] == "licensing@example.net" and lic["duty"][0]["email"] == "ops@example.net"
    assert out["tables"]["gate_log"][1]["by"] == "[address removed]"      # signed by someone with no name on record
    st = out["tables"]["study_teams"][0]["state_json"]
    assert list(st["roster"]) == ["name:eve-testperson"] and st["active"] == {"name:eve-testperson": "power_engineer"}
    assert st["roster"]["name:eve-testperson"] == {"id": "name:eve-testperson", "name": "Eve Testperson",
                                                   "verified": False, "email": ""}
    assert out["tables"]["requirements"][0]["text"] == "The bus shall supply 5 W @ 3.3 V."
    assert out["tables"]["requirements"][0]["note"] == "write to Eve Testperson"
    assert out["tables"]["gate_log"][0]["by"] == "Eve Testperson"
    assert "iap:eve.testperson@example.org" in json.dumps(doc)       # the input is not changed


async def test_other_exports_hold_no_address(client, study_obj, study):
    """Decision log, the pack's export context, the gate record and the logbook exports of a
    study worked on behind the sign-in proxy: people are named, no sign-in address appears."""
    await _seated_study(client, study)
    r = await client.post(f"/api/studies/{study}/team/decisions", headers=ANA,
                          json={"subject": "Orbit", "choice": "590 km SSO", "rationale": "revisit and lifetime",
                                "level": "mission"})
    assert r.status_code == 201, r.text
    # a gate record names the person who acted, not the sign-in address
    from starlette.requests import Request

    from spacecdf_server.routers.gates import _who
    scope = {"type": "http", "headers": [(k.lower().encode(), v.encode()) for k, v in ANA.items()]}
    assert _who(Request(scope), "") == "Ana Testperson"
    assert _who(Request({"type": "http", "headers": []}), " typed name ") == "typed name"
    seen = 0
    for url in (f"/api/studies/{study}/team/decisions/export?scope=team&format=json",
                f"/api/studies/{study}/team/decisions/export?scope=team&format=md",
                f"/api/studies/{study}/team/decisions/export?scope=team&format=csv",
                f"/api/studies/{study}/export-context", "/api/logbook/export?format=md",
                "/api/logbook/export?format=html", f"/api/studies/{study}/export"):
        resp = await client.get(url, headers=ANA)
        assert resp.status_code == 200, (url, resp.status_code, resp.text[:200])
        assert "@example.org" not in resp.text, url
        seen += 1
    assert seen == 7
    # the in-app views of the signed-in class still know who is who (reads stay open by ruling)
    assert "ana.testperson@example.org" in (await client.get(f"/api/studies/{study}/team", headers=ANA)).text


def test_display_safe_names_people_in_documents():
    from spacecdf_server.services import project_privacy as pp
    rec = {"history": [{"action": "start", "by": "ana.testperson@example.org"}, {"by": "iap:ben.testperson@example.org"},
                       {"by": "nobody.known@example.org"}],
           "licensing": {"contact_email": "licensing@example.net"}}
    out = pp.display_safe(rec, {"ana.testperson@example.org": "Ana Testperson", "ben.testperson@example.org": "Ben Testperson"})
    assert [h["by"] for h in out["history"]] == ["Ana Testperson", "Ben Testperson", "[address removed]"]
    assert out["licensing"]["contact_email"] == "licensing@example.net"
    assert pp.display_safe({"text": "no address here"}) == {"text": "no address here"}


# ── B: a failed write fails the request ───────────────────────────────────────────

def _break_writes(monkeypatch):
    """Every commit of the element repository's sessions fails as a locked database does."""
    from sqlalchemy.exc import OperationalError

    from spacecdf_server.db import element_repo
    real = element_repo.get_session_factory
    state = {"on": True}

    def factory():
        f = real()

        class Broken:
            def __call__(self):
                s = f()
                if state["on"]:
                    async def boom(*a, **k):
                        raise OperationalError("COMMIT", {}, Exception("database is locked"))
                    s.commit = boom
                return s
        return Broken()
    monkeypatch.setattr(element_repo, "get_session_factory", factory)
    return state


async def test_a_failed_element_write_answers_503_and_the_cache_stays_in_step(client, study_obj, study, monkeypatch):
    from spacecdf_server.routers import elements as el_router
    r = await client.post(f"/api/elements/?study_id={study}", json={"name": "EPS", "element_type": "subsystem", "mass_kg": 1.0})
    el = r.json()
    state = _break_writes(monkeypatch)

    r = await client.patch(f"/api/elements/{el['id']}", json={"version": el["version"], "mass_kg": 2.5})
    assert r.status_code == 503, r.text
    d = r.json()["detail"]
    assert d["error"] == d["code"] == "database_write_failed" and d["retry"] is True and d["cache_in_step"] is True
    assert "not saved" in d["message"]["en"] and "enregistrée" in d["message"]["fr"]
    assert "Traceback" not in r.text and "sqlalchemy" not in r.text.lower() and "locked" not in r.text
    # the cache holds what the database holds: the old mass, the old version
    assert el_router._elements[el["id"]]["mass_kg"] == 1.0
    assert el_router._elements[el["id"]]["version"] == el["version"]
    assert (await client.get(f"/api/elements/{el['id']}")).json()["mass_kg"] == 1.0

    # a failed create leaves nothing behind
    before = set(el_router._elements)
    r = await client.post(f"/api/elements/?study_id={study}", json={"name": "Ghost", "element_type": "subsystem"})
    assert r.status_code == 503 and set(el_router._elements) == before

    # a failed allocation is not kept either
    r = await client.post(f"/api/elements/{el['id']}/allocations", json={"budget_type": "cost", "allocation_value": 5.0})
    assert r.status_code == 503
    assert not [a for a in el_router._budget_allocations if a["element_id"] == el["id"]]

    # once the database answers again the same request goes through and survives a reload
    state["on"] = False
    r = await client.patch(f"/api/elements/{el['id']}", json={"version": el["version"], "mass_kg": 2.5})
    assert r.status_code == 200 and r.json()["mass_kg"] == 2.5
    el_router._elements.clear()
    await el_router.init_element_cache()
    assert el_router._elements[el["id"]]["mass_kg"] == 2.5


async def test_memory_only_mode_keeps_the_old_behaviour(client, study_obj, study, monkeypatch):
    from spacecdf_server.routers import elements as el_router
    el = (await client.post(f"/api/elements/?study_id={study}", json={"name": "EPS", "element_type": "subsystem"})).json()
    _break_writes(monkeypatch)
    monkeypatch.setenv("SPACECDF_MEMORY_ONLY", "1")
    r = await client.patch(f"/api/elements/{el['id']}", json={"version": el["version"], "mass_kg": 2.5})
    assert r.status_code == 200 and el_router._elements[el["id"]]["mass_kg"] == 2.5


async def test_requirement_study_and_team_writes_fail_visibly(client, study_obj, study, monkeypatch):
    from sqlalchemy.exc import OperationalError

    from spacecdf_server.db import requirement_repo, study_repo
    from spacecdf_server.db.errors import PersistenceError
    from spacecdf_server.seats import store as seat_store

    def broken():
        class F:
            def __call__(self):
                raise OperationalError("BEGIN", {}, Exception("attempt to write a readonly database"))
        return F()
    monkeypatch.setattr(requirement_repo, "get_session_factory", broken)
    r = await client.post("/api/requirements/", json={"id": "R-1", "study_id": study, "level": "mission", "text": "The mission shall work."})
    assert r.status_code == 503 and r.json()["detail"]["error"] == "database_write_failed"
    from spacecdf_server.routers.requirements import study_requirements
    assert not study_requirements(study)

    monkeypatch.setattr(study_repo, "get_session_factory", broken)
    with pytest.raises(PersistenceError):
        await study_repo.db_save_study(study_obj)
    monkeypatch.setattr(seat_store, "get_session_factory", broken)
    with pytest.raises(PersistenceError):
        await seat_store.save_team(study, {"version": 2, "holdings": {}})
    assert study not in seat_store._team            # the next read loads the stored document


async def test_the_server_refuses_to_start_without_its_database(monkeypatch):
    from spacecdf_server import app as app_mod
    from spacecdf_server.db.errors import DatabaseUnavailableAtStartup

    async def no_db():
        raise OSError("unable to open database file")
    monkeypatch.setattr(app_mod, "init_db", no_db)
    monkeypatch.delenv("SPACECDF_MEMORY_ONLY", raising=False)
    with pytest.raises(DatabaseUnavailableAtStartup) as exc:
        async with app_mod.lifespan(app_mod.app):
            pass
    msg = str(exc.value)
    assert "refuses to start" in msg and "DATABASE_URL" in msg and "SPACECDF_MEMORY_ONLY" in msg
    assert app_mod._safe_db_url("postgresql+asyncpg://scdf:secret@db.example.org/scdf") == \
        "postgresql+asyncpg://scdf:***@db.example.org/scdf"


# ── P5: the daily data closure in Budget › Data ───────────────────────────────────

async def test_budget_data_carries_the_daily_closure_or_says_it_is_not_computed(client, study_obj, study):
    await client.post(f"/api/studies/{study}/product-tree/default", json={"architecture": "single-leo", "mission_name": "DataSat"})
    els = (await client.get(f"/api/studies/{study}/elements")).json()
    sc = next(e for e in els if e["element_type"] == "system" and e["segment"] == "space")
    b = (await client.get(f"/api/elements/{sc['id']}/budget/data")).json()
    assert b["rate_view"] == "inputs" and "daily_closure" in b
    c = b["daily_closure"]
    if c is not None:        # the closure is in MB per day, with the parts the panel shows
        assert c["unit"] == "MB/day" and {"capacity_mb", "housekeeping_mb", "science_mb", "demand_mb", "margin_pct"} <= set(c)
    assert "daily_closure" not in (await client.get(f"/api/elements/{sc['id']}/budget/mass")).json()
    # the element list says where mass and power have a meaning (the Blocks tab reads it)
    by = {e["name"]: e for e in els}
    assert by["Space Segment"]["spacecraft_resources"] is True and sc["spacecraft_resources"] is True
    assert by["Ground Station"]["spacecraft_resources"] is False
    assert next(e for e in els if e["element_type"] == "mission")["spacecraft_resources"] is False


# ── P10: a stack with failed fit checks needs a waiver ────────────────────────────

async def test_a_stack_with_failed_checks_is_approved_only_with_a_waiver(client, study_obj, study):
    els = await build_stack(client, study)
    # an imager far too long for the structure: the column check fails
    img = els["Imager"]
    r = await client.patch(f"/api/elements/{img['id']}", json={"version": img["version"], "dimensions_mm": [98, 98, 600]})
    assert r.status_code == 200, r.text
    r = await client.post(f"/api/studies/{study}/stack/auto-place", json={})
    assert r.status_code == 200, r.text
    failed = [c["id"] for c in r.json()["proposal"]["checks"] if c["status"] == "fail"]
    assert "STACK-HEIGHT" in failed and r.json()["proposal"]["failed_checks"] == failed

    r = await client.post(f"/api/studies/{study}/stack/approve", json={})
    assert r.status_code == 409, r.text
    d = r.json()["detail"]
    assert d["error"] == d["code"] == "fit_checks_failed" and "STACK-HEIGHT" in [c["id"] for c in d["failed"]]
    assert "waiver" in d["message"]["en"] and "dérogation" in d["message"]["fr"]
    assert (await client.get(f"/api/studies/{study}/stack")).json()["approved"] is None
    # a word is no reason
    assert (await client.post(f"/api/studies/{study}/stack/approve", json={"waiver": "ok"})).status_code == 409

    why = "The imager length is the supplier's first estimate; the stack is rechecked when the drawing arrives."
    r = await client.post(f"/api/studies/{study}/stack/approve", json={"waiver": why}, headers=ANA)
    assert r.status_code == 200, r.text
    w = r.json()["approved"]["waiver"]
    assert w["reason"] == why and w["by"] == "Ana Testperson" and w["at"] and set(w["checks"]) == set(failed)
    # it is kept with the layout and reaches the review pack's context
    assert (await client.get(f"/api/studies/{study}/stack")).json()["approved"]["waiver"]["reason"] == why
    from spacecdf_server.services.export_context.sections.rollup import _stack_waiver
    sw = await _stack_waiver(study)
    assert sw["reason"] == why and sw["check_labels"]["STACK-HEIGHT"]["fr"]


async def test_a_stack_that_passes_needs_no_waiver_and_records_none(client, study_obj, study):
    await build_stack(client, study)
    r = await client.post(f"/api/studies/{study}/stack/auto-place", json={})
    assert not [c for c in r.json()["proposal"]["checks"] if c["status"] == "fail"]
    r = await client.post(f"/api/studies/{study}/stack/approve")
    assert r.status_code == 200 and r.json()["approved"]["waiver"] is None


def test_a_unit_housed_in_another_takes_no_slot_of_its_own():
    """Two cameras side by side in the optical bench (the example mission's payload bay)."""
    from spacecdf_server.services import stack_builder as sb
    sc = {"id": "sc", "element_type": "system", "name": "Sat", "segment": "space", "parent_id": None}

    def comp(i, name, mass, dom, dims=None, **perf):
        return {"id": i, "element_type": "component", "name": name, "segment": "space", "parent_id": "sc",
                "subsystem_domain": dom, "mass_kg": mass, "quantity": 1, "dimensions_mm": dims, "performance": perf}
    els = [sc, comp("st", "Frame", 0.3, "structure", kb_component_id=None),
           comp("bench", "Optical bench", 0.2, "payload", [96, 96, 90]),
           comp("c1", "Camera one", 0.19, "payload", [43, 43, 76], housed_in="Optical bench", housed_offset_mm=[-25, 0, 0]),
           comp("c2", "Camera two", 0.13, "payload", [33, 33, 84], housed_in="bench", housed_offset_mm=[26, 0, 0]),
           comp("hr", "Payload harness", 0.05, "payload", mount_class="distributed"),
           comp("flt", "Filter", 0.0, "payload", mount_class="none")]
    units = sb.collect_units(els)
    by = {u["id"]: u for u in units}
    assert "flt" not in by and by["hr"]["mech"]["mount_class"] == "distributed"
    assert by["c1"]["mech"]["mount_class"] == "housed" and by["bench"]["mech"]["stack_height_mm"] == 90
    env = sb.envelope("3U")
    real = sb.evaluate(sb.auto_place(units, env)[0] if isinstance(sb.auto_place(units, env), tuple) else sb.auto_place(units, env),
                       units, env)
    place = {p["element_id"]: p for p in real["placements"]}
    assert place["c1"]["housed_in"] == "bench" and place["c1"]["fits"] and place["c2"]["fits"]
    assert place["c1"]["center_mm"][0] == pytest.approx(place["bench"]["center_mm"][0] - 25)
    assert place["c1"]["center_mm"][2] == pytest.approx(place["bench"]["center_mm"][2])
    # the column holds the bench only: 90 mm, not 90 + 76 + 84
    assert real["columns"][0]["used_mm"] == pytest.approx(90.0, abs=0.5)
    assert {c["id"]: c["status"] for c in real["checks"]}["STACK-COLL"] == "pass"


# ── carried-over plain bugs ───────────────────────────────────────────────────────

async def test_a_repeat_of_what_is_already_so_is_marked_unchanged(client, study_obj, study):
    el = (await client.post(f"/api/elements/?study_id={study}", json={"name": "EPS", "element_type": "subsystem"})).json()
    r = await client.patch(f"/api/elements/{el['id']}", json={"version": el["version"], "name": "Power"})
    assert r.status_code == 200 and "x-c2o-unchanged" not in r.headers
    again = await client.patch(f"/api/elements/{el['id']}", json={"version": el["version"], "name": "Power"})
    assert again.status_code == 200 and again.headers.get("x-c2o-unchanged") == "1"
    assert again.json()["version"] == r.json()["version"]
    # the mark does not leak into the next request
    nxt = await client.patch(f"/api/elements/{el['id']}", json={"version": r.json()["version"], "name": "EPS"})
    assert nxt.status_code == 200 and "x-c2o-unchanged" not in nxt.headers


def test_the_study_socket_takes_the_name_after_connect(db_factory):
    from starlette.testclient import TestClient

    from spacecdf_server.app import app
    from spacecdf_server.routers import ws
    with TestClient(app) as tc:
        with tc.websocket_connect("/ws/study/sock-1?client_id=abc123") as a:
            assert a.receive_json()["you"]["name"] == "Anonymous"
            a.receive_json()                                    # users_update
            a.receive_json()                                    # locks_state
            a.send_json({"type": "hello", "name": "Ana Testperson"})
            assert a.receive_json() == {"type": "welcome", "you": {"id": "client:abc123", "name": "Ana Testperson"}}
            users = a.receive_json()
            assert users["type"] == "users_update" and users["users"][0]["name"] == "Ana Testperson"
            assert ws._study_contributors["sock-1"] == ["Ana Testperson"]
    import inspect
    src = inspect.getsource(ws.study_websocket)
    assert "hello" in src


def test_the_logbook_footer_under_the_course_hold_says_what_happens(monkeypatch, tmp_path):
    from datetime import datetime, timedelta, timezone

    from spacecdf_server.logbook import export, store as lb
    monkeypatch.setenv("SMO_LOGBOOK_KEEP_UNTIL", "2027-05-14")
    hold = lb.keep_until()
    assert hold is not None
    st = lb.LogbookStore()
    last = datetime(2027, 1, 12, 15, 0, tzinfo=timezone.utc)

    class F:
        last_write = last
    assert st.held_until(F) == hold
    exp = st.expires_at(F)
    assert exp == hold + timedelta(hours=st.retention_h)
    for lang, must, never in (("en", "until the end of the course", "after the last entry"),
                              ("fr", "jusqu’à la fin du cours", "après la dernière entrée")):
        line = export._footer(exp, st.retention_h, lang, timezone.utc)
        assert must in line and never not in line
        assert export.fmt_utc(hold) in line and export.fmt_utc(exp) in line
    # past the hold the usual rule and the usual sentence apply
    class G:
        last_write = hold + timedelta(days=3)
    assert st.held_until(G) is None
    line = export._footer(st.expires_at(G), st.retention_h, "en", timezone.utc)
    assert "after the last entry" in line
    monkeypatch.delenv("SMO_LOGBOOK_KEEP_UNTIL")
    assert st.held_until(F) is None
