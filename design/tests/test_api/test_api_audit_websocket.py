"""API audit 2026-12-14: what a second browser hears on the study websocket.

* every change the workbench shows live is announced, with the new version where the object has one;
* nothing of study A reaches a browser on study B;
* the session websocket no longer changes the element cache without the database;
* a broadcast does not wait on, or keep, a connection that is gone.
"""
from __future__ import annotations

import asyncio

import pytest


def _drain(ws, until_type: str, limit: int = 60) -> list[dict]:
    out = []
    for _ in range(limit):
        m = ws.receive_json()
        out.append(m)
        if m.get("type") == until_type:
            return out
    raise AssertionError(f"no {until_type} in {[m.get('type') for m in out]}")


@pytest.fixture()
def two(db_factory):
    from spacecdf_common.models.study import Study
    from spacecdf_server.db.models import StudyRow
    from spacecdf_server.routers import elements, requirements, studies

    async def rows():
        async with db_factory() as s:
            s.add(StudyRow(id="ws-A", name="A", meta_json={}))
            s.add(StudyRow(id="ws-B", name="B", meta_json={}))
            await s.commit()
    asyncio.run(rows())
    saved = dict(studies.get_study_store())
    for sid in ("ws-A", "ws-B"):
        studies.get_study_store()[sid] = Study(id=sid, name=sid)
    yield "ws-A", "ws-B"
    elements._elements.clear()
    elements._interfaces.clear()
    requirements.reset_requirement_cache()
    studies.get_study_store().clear()
    studies.get_study_store().update(saved)


def test_changes_reach_the_study_and_no_other(two):
    from fastapi.testclient import TestClient
    from spacecdf_server.app import app
    a_id, b_id = two
    c = TestClient(app)
    with c.websocket_connect(f"/ws/study/{a_id}?name=Ana&client_id=browser-a") as a, \
            c.websocket_connect(f"/ws/study/{b_id}?name=Ben&client_id=browser-b") as b:
        _drain(a, "locks_state")
        _drain(b, "locks_state")
        el = c.post(f"/api/elements/?study_id={a_id}", json={"name": "EPS", "element_type": "subsystem",
                                                            "subsystem_domain": "power"}).json()
        got = _drain(a, "element_created")
        el2 = c.post(f"/api/elements/?study_id={a_id}", json={"name": "OBC", "element_type": "subsystem",
                                                             "subsystem_domain": "obdh"}).json()
        _drain(a, "element_created")
        r = c.patch(f"/api/elements/{el['id']}", json={"version": el["version"], "name": "Power"})
        assert r.status_code == 200
        upd = _drain(a, "element_updated")[-1]
        assert (upd.get("element") or upd).get("version") == el["version"] + 1, upd
        i = c.post(f"/api/interfaces/?study_id={a_id}", json={"name": "pwr", "interface_type": "power",
                                                             "from_element_id": el["id"], "to_element_id": el2["id"]}).json()
        _drain(a, "interface_changed")   # a new link is announced as a change
        c.patch(f"/api/interfaces/{i['id']}", json={"version": i["version"], "status": "accepted"})
        ch = _drain(a, "interface_changed")[-1]
        assert ch["interface"]["version"] == i["version"] + 1 and ch["interface"]["status"] == "accepted"
        c.post("/api/requirements/", json={"id": "REQ-W1", "study_id": a_id, "level": "system", "text": "t"})
        _drain(a, "requirement_created")
        assert got  # A heard its own changes
        # B: its first change event is its own; nothing of A came before it
        c.post(f"/api/elements/?study_id={b_id}", json={"name": "B-only", "element_type": "subsystem"})
        heard = _drain(b, "element_created")
        changes = [m for m in heard if m.get("type") not in ("users_update", "locks_state")]
        assert len(changes) == 1 and (changes[0].get("element") or {}).get("study_id") == b_id, changes


def test_session_socket_does_not_change_the_cache(two):
    from fastapi.testclient import TestClient
    from spacecdf_server.app import app
    from spacecdf_server.routers import elements
    c = TestClient(app)
    a_id, _ = two
    sess = c.post("/api/sessions/", json={"study_id": a_id, "name": "s"})
    if sess.status_code != 200:
        pytest.skip(f"no session route here: {sess.status_code}")
    sid = sess.json().get("session_id") or sess.json().get("id")
    before = dict(elements._elements)
    with c.websocket_connect(f"/ws/session/{sid}?position_id=power_engineer&display_name=Ana") as ws:
        ws.send_json({"type": "element_create", "study_id": a_id, "element": {"name": "ghost"}})
        for _ in range(10):
            m = ws.receive_json()
            if m.get("type") == "error":
                assert m.get("code") == "use_rest"
                break
    assert elements._elements == before


async def test_a_dead_connection_is_dropped_and_does_not_hold_the_broadcast():
    from spacecdf_server.routers import ws as ws_mod

    class Stuck:
        def __init__(self):
            self.closed = []

        async def send_json(self, m):
            await asyncio.sleep(60)

        async def close(self, code=1000):
            self.closed.append(code)

    class Gone:
        async def send_json(self, m):
            raise RuntimeError("closed")

    class Live:
        def __init__(self):
            self.got = []
            self.closed = []

        async def send_json(self, m):
            self.got.append(m)

        async def close(self, code=1000):
            self.closed.append(code)

    live = Live()
    stuck = Stuck()
    ws_mod._study_connections["ws-T"] = {"stuck": stuck, "gone": Gone(), "live": live}
    old = ws_mod.SEND_TIMEOUT_S
    ws_mod.SEND_TIMEOUT_S = 0.2
    try:
        t = asyncio.get_running_loop().time()
        await ws_mod._broadcast_study("ws-T", {"type": "x"})
        assert asyncio.get_running_loop().time() - t < 2
        assert live.got == [{"type": "x"}]
        assert set(ws_mod._study_connections["ws-T"]) == {"live"}
        # a dropped connection is closed, so its browser sees it and reconnects (2026-12-15):
        # left open it stayed connected and received nothing more
        await asyncio.sleep(0.05)
        assert stuck.closed == [1013] and live.closed == []
    finally:
        ws_mod.SEND_TIMEOUT_S = old
        ws_mod._study_connections.pop("ws-T", None)
