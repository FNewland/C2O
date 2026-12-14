"""API audit 2026-12-14: every route, benign and malformed input, never a 5xx.

One test per router module (parametrised from the app's own route table, so a new route is
covered the day it is added). Each route is called three ways on a small study (a mission, a
spacecraft, two subsystems, a link and a requirement):

* benign: real ids where the path names one, an empty JSON object as the body;
* unknown: every id in the path unknown, ``?study_id`` unknown;
* malformed: a list body, a body of wrong types, a body that is not JSON.

Allowed above 499: 501 and 503 from services switched off by configuration (COMET push, the AI
advisor) or missing an optional package (the Capella, ECSS-E-TM-10-25 and SysML v2 exporters
answer 501 ``exporter_unavailable`` without ``capellambse``).
"""
from __future__ import annotations

import re
from collections import defaultdict

import pytest
from httpx import ASGITransport, AsyncClient

from tests.test_api.conftest import make_element, make_interface, make_requirement

ALLOWED_5XX = {501, 503}
#: Generated exports of 5 to 20 s each: called benignly only (their input is the study, not the body).
HEAVY = ("/sim-config", "/exports/smo/", "/diagrams-document")
BAD_BODIES = ([1, 2], {"study_id": 5, "name": {"x": 1}, "version": "abc", "value": [1], "text": 7, "ids": "x"}, b"{not json")
ORDER = {"GET": 0, "POST": 1, "PUT": 2, "PATCH": 3, "DELETE": 4}


def _walk(routes, prefix=""):
    from fastapi.routing import APIRoute
    for r in routes:
        if type(r).__name__ == "_IncludedRouter":
            yield from _walk(r.original_router.routes, prefix + (r.include_context.prefix or ""))
        elif isinstance(r, APIRoute):
            for m in sorted(r.methods - {"HEAD", "OPTIONS"}):
                yield m, prefix + r.path, r


def _by_module() -> dict[str, list]:
    from spacecdf_server.app import app
    out: dict[str, list] = defaultdict(list)
    for m, path, r in _walk(app.routes):
        out[r.endpoint.__module__.replace("spacecdf_server.", "")].append((m, path, r))
    for mod in out:
        # deletes last, and the study itself (and the person's logbook) at the very end
        out[mod].sort(key=lambda t: (ORDER[t[0]], t[1] in ("/api/studies/{study_id}", "/api/logbook")))
    return out


MODULES = _by_module()


def route_count() -> int:
    return sum(len(v) for v in MODULES.values())


@pytest.mark.parametrize("module", sorted(MODULES))
async def test_no_5xx(module, client, study_obj, study, monkeypatch, tmp_path):
    from spacecdf_server.app import app
    monkeypatch.setenv("SPACECDF_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("SMO_LOGBOOK_DIR", str(tmp_path / "logbook"))
    mission = await make_element(client, study, "Mission", "mission")
    sc = await make_element(client, study, "Spacecraft", "system", parent_id=mission["id"])
    eps = await make_element(client, study, "EPS", "subsystem", parent_id=sc["id"], subsystem_domain="power")
    obc = await make_element(client, study, "OBC", "subsystem", parent_id=sc["id"], subsystem_domain="obdh")
    iface = await make_interface(client, study, eps["id"], obc["id"], "pwr", "power")
    req = await make_requirement(client, study, "REQ-001")
    real = {"study_id": study, "element_id": eps["id"], "mode_id": eps["id"], "interface_id": iface["id"],
            "iid": iface["id"], "req_id": req["id"], "rid": req["id"], "requirement_id": req["id"]}
    failures: list[str] = []
    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url="http://test", timeout=120) as c:
        for method, path, route in MODULES[module]:
            takes_sid = any(p.name == "study_id" for p in route.dependant.query_params)
            cases: list[tuple[str, dict, object]] = []
            url = re.sub(r"\{([^}]+)\}", lambda mt: real.get(mt.group(1).split(":")[0], "no-such-id"), path)
            cases.append((url, {"study_id": study} if takes_sid else {}, None if method in ("GET", "DELETE") else {}))
            if "{" in path:
                cases.append((re.sub(r"\{[^}]+\}", "no-such-id", path), {"study_id": "no-such-study"} if takes_sid else {},
                              None if method in ("GET", "DELETE") else {}))
            if method in ("POST", "PUT", "PATCH") and not any(k in path for k in HEAVY):
                cases += [(url, {"study_id": study} if takes_sid else {}, b) for b in BAD_BODIES]
            for u, params, body in cases:
                if isinstance(body, bytes):
                    r = await c.request(method, u, params=params, content=body, headers={"content-type": "application/json"})
                elif body is None:
                    r = await c.request(method, u, params=params)
                else:
                    r = await c.request(method, u, params=params, json=body)
                if r.status_code >= 500 and r.status_code not in ALLOWED_5XX:
                    failures.append(f"{r.status_code} {method} {path} body={str(body)[:40]} -> {r.text[:160]}")
    assert not failures, "\n".join(failures)


async def test_wrong_types_in_free_form_bodies_answer_422(client, study_obj, study):
    """Routes that take a plain dict body: a value of the wrong type is the caller's (422
    ``bad_input`` with the reason), where before it was a bare 500 from deep inside."""
    await make_element(client, study, "Mission", "mission")
    cases = [
        ("POST", f"/api/studies/{study}/cost/items", {"name": {"x": 1}}),
        ("POST", "/api/requirements/", {"study_id": study, "level": "system", "text": "t", "acceptance": {"a": 1}}),
        ("POST", "/api/requirements/", {"study_id": study, "level": "system", "text": "t", "open_item": "zz"}),
        ("POST", "/api/lifecycle/regulatory/rsssa", {"study_id": study, "mission_type": "earth_observation"}),
        ("POST", "/api/lifecycle/beyond-leo/dsn-link", {"distance_au": "far"}),
    ]
    for method, url, body in cases:
        r = await client.request(method, url, json=body)
        assert r.status_code == 422, (url, r.status_code, r.text[:200])
        assert r.json()["detail"]["error"] == "bad_input", r.text[:200]


async def test_requirement_bulk_edit_reports_what_it_could_not_save(client, study_obj, study, monkeypatch):
    from spacecdf_server.db.requirement_repo import RequirementStoreError
    from spacecdf_server.routers import requirements as rq
    for rid in ("REQ-B1", "REQ-B2", "REQ-B3"):
        await make_requirement(client, study, rid)
    real = rq.db_update_requirement

    async def flaky(req_id, req):
        if req_id == "REQ-B2":
            raise RequirementStoreError("db_update_requirement REQ-B2: disk full")
        return await real(req_id, req)
    monkeypatch.setattr(rq, "db_update_requirement", flaky)
    r = await client.patch("/api/requirements/bulk", json={"study_id": study, "ids": ["REQ-B1", "REQ-B2", "REQ-B3"],
                                                          "changes": {"status": "approved"}})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["updated"] == 2 and body["ids"] == ["REQ-B1", "REQ-B3"]
    assert [f["id"] for f in body["failed"]] == ["REQ-B2"]
    assert rq._requirements["REQ-B2"]["status"] != "approved"
