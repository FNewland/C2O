"""Mission values on the tools host (mission_values.py): loading the SpaceCDF register export
into the person's workspace, a case that takes a value from it ({register: key}), and the flags a
case gets: a typed value that differs from the register, a register that moved since the last run."""
import json

import pytest
import yaml

from c2o_web import i18n
from c2o_web_testlib import wait_run, who

A, B = "alice@c2o.live", "bob@c2o.live"
SQUARE = "c2o.webfake.square/1"


def export(x=3.0, version=5, **more):
    params = {"demo.x": {"value": x, "unit": "", "status": "working", "version": 1 if x == 3.0 else 2,
                         "changed_at": "2026-12-01T15:00:00+00:00", "name": {"en": "Side of the square", "fr": "Côté du carré"}},
              "demo.unknown": {"value": None, "unit": "kg", "status": "unknown", "version": 0}}
    params.update(more)
    return {"schema": "c2o.register.mission_values/1", "study": {"id": "3f2a91c0", "name": "EOSAT-1"},
            "exported_at": "2026-12-16T15:07:27+00:00", "version": version, "parameters": params}


@pytest.fixture(autouse=True)
def _binding(monkeypatch):
    """The fake tool's ``x`` is known to hold the register's ``demo.x``."""
    from c2o_core import register as reg
    monkeypatch.setitem(reg.BINDINGS, SQUARE, {"x": "demo.x"})


async def put_case(c, name, body, email=A):
    r = await c.put(f"/api/tools/webfake/cases/{name}", json={"yaml": yaml.safe_dump(body, sort_keys=False)}, headers=who(email))
    assert r.status == 200, await r.text()


async def load(c, doc, email=A, as_yaml=False):
    text = yaml.safe_dump(doc) if as_yaml else json.dumps(doc)
    return await c.put("/api/register", json={"text": text}, headers=who(email))


async def run(c, name, email=A):
    r = await c.post("/api/tools/webfake/runs", json={"source": "case", "name": name}, headers=who(email))
    if r.status != 202:
        return r, None
    return r, await wait_run(c, email, "webfake", (await r.json())["id"])


async def check(c, name, email=A):
    r = await c.get(f"/api/tools/webfake/cases/{name}/register", headers=who(email))
    assert r.status == 200, await r.text()
    return await r.json()


async def test_load_is_checked_private_and_removable(cfg, make_client):
    c = await make_client(cfg)
    assert (await (await c.get("/api/register", headers=who(A))).json()) == {"loaded": False}
    r = await load(c, dict(export(), schema="c2o.other/1"))
    assert r.status == 400 and (await r.json())["error"] == "err.register_schema"
    r = await c.put("/api/register", json={"text": "{not json"}, headers=who(A))
    assert r.status == 400 and (await r.json())["error"] == "err.register_bad"
    r = await c.put("/api/register", json={"text": "x" * 300_000}, headers=who(A))
    assert r.status == 413
    r = await c.put("/api/register", json={"text": json.dumps(export())},
                    headers={k: v for k, v in who(A).items() if k != "X-C2O-Tools"})
    assert r.status == 403                                              # not from this site's pages
    r = await load(c, export(), as_yaml=True)
    assert r.status == 200
    j = await r.json()
    assert j["loaded"] and j["study"] == {"id": "3f2a91c0", "name": "EOSAT-1"} and j["version"] == 5
    assert j["parameters"] == 2 and j["known"] == 1 and j["values"]["demo.x"]["value"] == 3.0
    assert j["values"]["demo.unknown"]["value"] is None                 # unknown stays unknown
    # the file is the person's own: nobody else reads it
    assert (await (await c.get("/api/register", headers=who(B))).json()) == {"loaded": False}
    assert (await c.get("/api/register")).status == 401
    assert (await (await c.delete("/api/register", headers=who(A))).json()) == {"deleted": True}
    assert (await (await c.get("/api/register", headers=who(A))).json()) == {"loaded": False}
    await load(c, export())
    await c.delete("/api/me", headers=who(A))                           # deleting the workspace deletes it too
    assert (await (await c.get("/api/register", headers=who(A))).json()) == {"loaded": False}


async def test_a_case_takes_its_value_from_the_register(cfg, make_client):
    c = await make_client(cfg)
    case = {"schema": SQUARE, "title": "square from the register", "x": {"register": "demo.x"}, "limit": 100}
    await put_case(c, "reg.yaml", case)
    # no mission values loaded: the run is refused with the reason, in the person's language
    r, _ = await run(c, "reg.yaml")
    assert r.status == 409 and (await r.json())["error"] == "err.register_missing"
    r = await c.post("/api/tools/webfake/runs?lang=fr", json={"source": "case", "name": "reg.yaml"}, headers=who(A))
    assert "valeur de mission" in (await r.json())["message"]
    assert (await load(c, export(x=4.0))).status == 200
    r, res = await run(c, "reg.yaml")
    assert r.status == 202 and res["status"]["state"] == "done"
    assert res["numbers"]["rows"] == [["y", "16.0", "-"]]               # 4 squared: the register's value was used
    st = res["status"]
    assert st["register"]["study"]["name"] == "EOSAT-1" and st["register"]["version"] == 5
    assert st["register"]["used"] == {"demo.x": {"value": 4.0, "unit": "", "version": 2}}
    assert st["seeded_from"] == [{"tool": "spacecdf", "case": "EOSAT-1", "output": "register: demo.x", "value": 4.0,
                                 "into": "x", "version": 2}]
    # the saved case keeps the reference: the next run takes the value the register has then
    saved = yaml.safe_load((await (await c.get("/api/tools/webfake/cases/reg.yaml", headers=who(A))).json())["yaml"])
    assert saved["x"] == {"register": "demo.x"}
    await load(c, export(x=5.0, version=6))
    _r, res = await run(c, "reg.yaml")
    assert res["numbers"]["rows"] == [["y", "25.0", "-"]]
    # a value the register does not have yet refuses the run: never a guess, never zero
    await put_case(c, "unk.yaml", {"schema": SQUARE, "x": {"register": "demo.unknown"}})
    r, _ = await run(c, "unk.yaml")
    j = await r.json()
    assert r.status == 409 and j["error"] == "err.register_unknown" and "demo.unknown" in j["message"]
    await put_case(c, "nokey.yaml", {"schema": SQUARE, "x": {"register": "demo.absent"}})
    r, _ = await run(c, "nokey.yaml")
    assert r.status == 409 and (await r.json())["error"] == "err.register_no_key"
    # a case without references runs as before, register or not
    await put_case(c, "typed.yaml", {"schema": SQUARE, "x": 2})
    _r, res = await run(c, "typed.yaml")
    assert res["numbers"]["rows"] == [["y", "4.0", "-"]] and "register" not in res["status"]


async def test_typed_value_that_differs_and_use_the_register(cfg, make_client):
    c = await make_client(cfg)
    await put_case(c, "mine.yaml", {"schema": SQUARE, "title": "typed", "x": 2, "limit": 100})
    ck = await check(c, "mine.yaml")
    assert ck["register"] is None and ck["follows"] == 0 and ck["bound"] == 1
    assert ck["typed"] == [{"path": "x", "key": "demo.x", "typed": 2, "other_reference": None, "differs": None}]
    await load(c, export(x=3.0))
    ck = await check(c, "mine.yaml")
    row = ck["typed"][0]
    assert row["differs"] is True and row["register_value"] == 3.0 and row["typed"] == 2 and ck["differs"] == 1
    assert row["name"]["fr"] == "Côté du carré"
    await put_case(c, "same.yaml", {"schema": SQUARE, "x": 3})
    assert (await check(c, "same.yaml"))["typed"][0]["differs"] is False
    # one press replaces the typed number by the reference
    r = await c.post("/api/tools/webfake/cases/mine.yaml/register", json={"paths": ["x"]}, headers=who(A))
    assert r.status == 200
    j = await r.json()
    assert j["changed"] == ["x"] and j["follows"] == 1 and j["typed"] == [] and j["differs"] == 0
    assert j["references"][0]["value"] == 3.0 and j["references"][0]["status"] == "working"
    saved = yaml.safe_load((await (await c.get("/api/tools/webfake/cases/mine.yaml", headers=who(A))).json())["yaml"])
    assert saved == {"schema": SQUARE, "title": "typed", "x": {"register": "demo.x"}, "limit": 100}
    r = await c.post("/api/tools/webfake/cases/mine.yaml/register", json={}, headers=who(A))
    assert (await r.json())["changed"] == []                            # nothing typed is left
    r = await c.post("/api/tools/webfake/cases/mine.yaml/register", json={"paths": "x"}, headers=who(A))
    assert r.status == 400
    assert (await c.get("/api/tools/webfake/cases/absent.yaml/register", headers=who(A))).status == 404
    # another person's case of the same name is not reachable
    assert (await c.get("/api/tools/webfake/cases/mine.yaml/register", headers=who(B))).status == 404


async def test_stale_when_the_register_moved_since_the_last_run(cfg, make_client):
    c = await make_client(cfg)
    await put_case(c, "reg.yaml", {"schema": SQUARE, "x": {"register": "demo.x"}})
    await load(c, export(x=3.0))
    ck = await check(c, "reg.yaml")
    assert ck["stale"] == [] and ck["last_run"] is None                  # never run: nothing to be stale against
    _r, res = await run(c, "reg.yaml")
    assert res["status"]["state"] == "done"
    ck = await check(c, "reg.yaml")
    assert ck["stale"] == [] and ck["last_run"]["register_version"] == 5
    # SpaceCDF moves the value; the person loads the new export
    await load(c, export(x=3.5, version=9))
    ck = await check(c, "reg.yaml")
    assert [(s["key"], s["was"], s["now"]) for s in ck["stale"]] == [("demo.x", 3.0, 3.5)]
    assert ck["register"]["version"] == 9 and ck["last_run"]["register_version"] == 5
    # a newer export in which this case's values did not move is not stale
    await load(c, export(x=3.0, version=12, **{"other.thing": {"value": 1.0, "unit": "kg", "status": "working", "version": 4}}))
    assert (await check(c, "reg.yaml"))["stale"] == []
    await load(c, export(x=3.5, version=13))
    _r, res = await run(c, "reg.yaml")                                   # run again: up to date
    assert res["numbers"]["rows"] == [["y", "12.25", "-"]]
    assert (await check(c, "reg.yaml"))["stale"] == []


async def test_tool_page_has_the_section_in_both_languages(cfg, make_client):
    c = await make_client(cfg)
    en = await (await c.get("/webfake", headers=who(A))).text()
    assert 'id="mission-values"' in en and "Mission values from SpaceCDF" in en and "/static/register.js" in en
    fr = await (await c.get("/webfake?lang=fr", headers=who(A))).text()
    assert "Valeurs de mission issues de SpaceCDF" in fr
    js = await c.get("/static/register.js")
    assert js.status == 200 and js.content_type == "text/javascript"
    assert i18n.status()["fr"] == []                                    # every English key has its French
    for key in ("mv.title", "mv.state.differs", "mv.stale", "err.register_missing", "err.register_unknown"):
        assert i18n.t(key, "fr") != i18n.t(key, "en")
