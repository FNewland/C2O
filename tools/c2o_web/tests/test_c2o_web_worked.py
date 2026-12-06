"""Worked example: view, load, clear, compare; confinement and CSRF; the comparison maths."""
import re
from dataclasses import replace

import pytest

from c2o_core import mission
from c2o_web import compare, worked
from c2o_web_mission_fixture import CASE, RUN, make_package
from c2o_web_testlib import wait_run, who

A, B = "alice@c2o.live", "bob@c2o.live"
NO_CSRF = {"X-Goog-Authenticated-User-Email": f"accounts.google.com:{A}"}


@pytest.fixture
def mcfg(cfg, tmp_path):
    make_package(tmp_path / "missions")
    return replace(cfg, missions_dir=tmp_path / "missions")


def _snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


async def _cases(c, email):
    return [x["name"] for x in (await (await c.get("/api/tools/webfake/cases", headers=who(email))).json())["cases"]]


# ---------------------------------------------------------------- no package installed
async def test_no_package_means_no_example(cfg, make_client, tmp_path):
    c = await make_client(replace(cfg, missions_dir=tmp_path / "absent"))
    r = await c.get("/missions", headers=who(A))
    assert r.status == 200 and "No worked example is installed" in await r.text()
    assert (await (await c.get("/api/missions", headers=who(A))).json())["missions"] == []
    page = await (await c.get("/webfake", headers=who(A))).text()
    assert "/webfake/example" not in page
    assert (await c.get("/webfake/example", headers=who(A))).status == 404
    assert (await c.get("/webfake/compare", headers=who(A))).status == 404
    assert (await c.post("/api/missions/demo/load", json={}, headers=who(A))).status == 404


async def test_refused_package_is_hidden_and_named_to_instructors(cfg, make_client, tmp_path):
    root = make_package(tmp_path / "missions")
    (root / "cases" / "webfake" / "ex_square.yaml").write_text("schema: c2o.webfake.square/1\nx: 99\n")
    c = await make_client(replace(cfg, missions_dir=tmp_path / "missions"))
    assert (await (await c.get("/api/missions", headers=who(A))).json())["missions"] == []
    assert (await c.get("/webfake/example", headers=who(A))).status == 404
    assert "manifest.hash" not in await (await c.get("/missions", headers=who(A))).text()
    assert "manifest.hash" in await (await c.get("/missions", headers=who("prof@c2o.live"))).text()


# ---------------------------------------------------------------- the read-only views
async def test_mission_page_shows_the_thread(mcfg, make_client):
    c = await make_client(mcfg)
    html = await (await c.get("/missions/demo", headers=who(A))).text()
    assert html.count("<h1") == 1 and "Demo mission" in html
    assert html.index('id="s-up"') < html.index('id="s-square"')
    assert 'class="wx-rail"' in html and "Preliminary definition" in html
    assert 'href="#s-up"' in html                                         # square is seeded from up
    assert "Approved" in html and "APR-0001" in html
    assert html.count('data-slot="mission-context"') == 1 and "Read only, package version 1" in html
    fr = await (await c.get("/missions/demo?lang=fr", headers=who(A))).text()
    assert "Mission de démonstration" in fr and "Définition préliminaire" in fr
    j = await (await c.get("/api/missions/demo", headers=who(A))).json()
    assert [s["id"] for s in j["thread"]] == ["up", "square"]
    assert j["thread"][1]["upstream"] == ["up"] and j["thread"][0]["installed"] is False
    assert (await c.get("/missions/nope", headers=who(A))).status == 404


async def test_tool_example_view(mcfg, make_client):
    c = await make_client(mcfg)
    page = await (await c.get("/webfake", headers=who(A))).text()
    assert 'href="/webfake/example?mission=demo"' in page and 'href="/webfake/compare?mission=demo"' in page
    html = await (await c.get("/webfake/example", headers=who(A))).text()
    assert html.count("<h1") == 1
    assert "x: 3" in html and "ex_square.yaml" in html                       # the case
    assert "APR-0001" in html and "Square of the seeded value." in html      # the approval
    assert "matches the case files" in html
    assert 'href="/elsewhere/example?mission=demo#step-up"' in html          # seeded from
    assert "y below 100" in html and "1 of 1 checks passed." in html          # the run
    assert "run in fr" in html
    assert f"/api/missions/demo/files/runs/webfake/{RUN}/out/webfake_square.png" in html
    assert not re.search(r"<script(?![^>]*\bsrc=)", html)                     # CSP: no inline script
    # files: listed ones only, unchanged
    r = await c.get("/api/missions/demo/files/cases/webfake/ex_square.yaml", headers=who(A))
    assert r.status == 200 and "x: 3" in await r.text()
    for bad in ("mission.yaml", "cases/../mission.yaml", "../demo/mission.yaml", "%2e%2e/x", "cases/webfake/none.yaml"):
        assert (await c.get(f"/api/missions/demo/files/{bad}", headers=who(A))).status == 404, bad


async def test_example_page_draws_the_stored_graphic_view(cfg, make_client, tmp_path):
    import json
    root = make_package(tmp_path / "missions")
    wr = root / "runs" / "webfake" / RUN / "web_result.json"
    doc = json.loads(wr.read_text())
    doc["viz"] = {"verdicts": [{"label": "y", "value": 9.0, "unit": "m", "status": "pass"}], "panels": []}
    doc["view"] = {"charts": [{"id": "old"}]}
    wr.write_text(json.dumps(doc))
    mission.write_manifest(root)
    c = await make_client(replace(cfg, missions_dir=tmp_path / "missions"))
    html = await (await c.get("/webfake/example", headers=who(A))).text()
    assert 'class="wx-viz-run" data-viz-run="' in html and "&quot;verdicts&quot;" in html
    assert "/static/viz/viz_app.js" in html and 'class="wx-charts"' not in html   # the view replaces old charts
    assert html.index("wx-viz-run") < html.index("y below 100")                    # pictures before the tables


async def test_changed_file_is_not_served(mcfg, make_client):
    c = await make_client(mcfg)
    assert (await c.get("/webfake/example", headers=who(A))).status == 200      # checked and cached
    (mcfg.missions_dir / "demo" / "cases" / "webfake" / "ex_square.yaml").write_text("schema: x\nevil: 1\n")
    assert (await c.get("/api/missions/demo/files/cases/webfake/ex_square.yaml", headers=who(A))).status == 404
    html = await (await c.get("/webfake/example", headers=who(A))).text()
    assert "evil" not in html and "no longer matches" in html
    r = await c.post("/api/missions/demo/load", json={"tool": "webfake"}, headers=who(A))
    assert r.status == 404 and await _cases(c, A) == []


# ---------------------------------------------------------------- load and clear
async def test_load_then_clear_one_tool(mcfg, make_client):
    c = await make_client(mcfg)
    root = mcfg.missions_dir / "demo"
    before = _snapshot(root)
    assert (await c.post("/api/missions/demo/load", json={"tool": "webfake"}, headers=NO_CSRF)).status == 403
    r = await c.post("/api/missions/demo/load", json={"tool": "webfake"}, headers=who(A))
    assert r.status == 200 and (await r.json())["written"] == [{"tool": "webfake", "name": "ex_square.yaml"}]
    assert await _cases(c, A) == ["ex_square.yaml"] and await _cases(c, B) == []
    r = await c.post("/api/missions/demo/load", json={"tool": "webfake"}, headers=who(A))
    assert (await r.json())["written"] == []                                   # same content: nothing to do
    # my edited copy is not overwritten without asking
    await c.put("/api/tools/webfake/cases/ex_square.yaml", json={"yaml": "schema: c2o.webfake.square/1\nx: 5\n"},
                headers=who(A))
    r = await c.post("/api/missions/demo/load", json={"tool": "webfake"}, headers=who(A))
    assert r.status == 409 and (await r.json())["conflicts"] == [{"tool": "webfake", "name": "ex_square.yaml"}]
    assert "x: 5" in (await (await c.get("/api/tools/webfake/cases/ex_square.yaml", headers=who(A))).json())["yaml"]
    r = await c.post("/api/missions/demo/load", json={"tool": "webfake", "overwrite": True}, headers=who(A))
    assert r.status == 200
    assert "x: 3" in (await (await c.get("/api/tools/webfake/cases/ex_square.yaml", headers=who(A))).json())["yaml"]
    # a step tool that is not in the thread, or not installed
    assert (await c.post("/api/missions/demo/load", json={"tool": "nope"}, headers=who(A))).status == 400
    assert (await c.post("/api/missions/demo/load", json={"tool": "elsewhere"}, headers=who(A))).status == 400
    # Bob's own case survives Alice's clear
    await c.put("/api/tools/webfake/cases/bob.yaml", json={"yaml": "schema: c2o.webfake.square/1\nx: 1\n"}, headers=who(B))
    rr = await c.post("/api/tools/webfake/runs", json={"source": "case", "name": "ex_square.yaml"}, headers=who(A))
    await wait_run(c, A, "webfake", (await rr.json())["id"])
    counts = await (await c.get("/api/missions/demo/workspace", headers=who(A))).json()
    assert counts["tools"]["webfake"] == {"cases": 1, "runs": 1}
    # the confirmation step
    assert (await c.post("/api/missions/demo/clear", json={"tool": "webfake"}, headers=who(A))).status == 400
    assert (await c.post("/api/missions/demo/clear", json={"tool": "webfake", "confirm": "demo"},
                         headers=who(A))).status == 400
    assert (await c.post("/api/missions/demo/clear", json={"tool": "webfake", "confirm": "webfake"},
                         headers=NO_CSRF)).status == 403
    r = await c.post("/api/missions/demo/clear", json={"tool": "webfake", "confirm": "webfake"}, headers=who(A))
    assert r.status == 200 and (await r.json())["deleted_cases"] == 1 and (await r.json())["deleted_runs"] == 1
    assert await _cases(c, A) == [] and await _cases(c, B) == ["bob.yaml"]
    assert _snapshot(root) == before                                           # the package never changes
    mission.load(root)


async def test_load_and_clear_the_whole_thread(mcfg, make_client):
    c = await make_client(mcfg)
    r = await c.post("/api/missions/demo/load", json={}, headers=who(A))
    assert r.status == 200 and [w["tool"] for w in (await r.json())["written"]] == ["webfake"]   # installed tools only
    assert (await c.post("/api/missions/demo/clear", json={"confirm": "webfake"}, headers=who(A))).status == 400
    r = await c.post("/api/missions/demo/clear", json={"confirm": "demo"}, headers=who(A))
    assert r.status == 200 and await _cases(c, A) == []


# ---------------------------------------------------------------- loaded cases show the example's result
async def _runs(c, email):
    return (await (await c.get("/api/tools/webfake/runs", headers=who(email))).json())["runs"]


async def test_loaded_case_shows_the_example_result_until_edited(mcfg, make_client):
    import io
    import zipfile
    c = await make_client(mcfg)
    root = mcfg.missions_dir / "demo"
    before = _snapshot(root)
    assert await _runs(c, A) == []
    await c.post("/api/missions/demo/load", json={"tool": "webfake"}, headers=who(A))
    runs = await _runs(c, A)
    assert [(r["id"], r["case"], r["source"], r["state"], r["passed"]) for r in runs] == [
        (RUN, "ex_square.yaml", "worked", "done", True)]
    assert await _runs(c, B) == []                                            # Alice's link only
    j = await (await c.get(f"/api/tools/webfake/runs/{RUN}", headers=who(A))).json()
    assert j["status"]["source"] == "worked" and j["status"]["case"] == "ex_square.yaml"
    assert j["checks"][0]["name"] == "y below 100" and j["numbers"]["rows"] == [["y", "9.0", "m"]]
    assert j["figures"] == ["webfake_square.png"] and "Example square" in j["markdown_html"]
    r = await c.get(f"/api/tools/webfake/runs/{RUN}/files/webfake_square.png", headers=who(A))
    assert r.status == 200 and r.content_type == "image/png"
    for bad in ("status.json", "..", "../status.json", ".hidden", "none.png"):
        assert (await c.get(f"/api/tools/webfake/runs/{RUN}/files/{bad}", headers=who(A))).status == 404, bad
    z = zipfile.ZipFile(io.BytesIO(await (await c.get(f"/api/tools/webfake/runs/{RUN}/download", headers=who(A))).read()))
    assert {"case/ex_square.yaml", "results/NUMBERS.md", "results/web_result.json"} <= set(z.namelist())
    assert (await c.get(f"/api/tools/webfake/runs/{RUN}", headers=who(B))).status == 404
    assert (await c.get(f"/api/tools/webfake/runs/{RUN}/files/webfake_square.png", headers=who(B))).status == 404
    # the comparison takes the linked run as mine: everything the same
    j = await (await c.get("/api/missions/demo/compare/webfake", headers=who(A))).json()
    assert j["mine_run"] == RUN and {o["status"] for o in j["outputs"]} == {"same"}
    html = await (await c.get("/webfake/compare", headers=who(A))).text()
    assert "Your case is unchanged since you loaded it" in html
    # an edit ends the link; the same text again brings it back
    await c.put("/api/tools/webfake/cases/ex_square.yaml", json={"yaml": "schema: c2o.webfake.square/1\nx: 5\n"},
                headers=who(A))
    assert await _runs(c, A) == []
    assert (await c.get(f"/api/tools/webfake/runs/{RUN}", headers=who(A))).status == 404
    j = await (await c.get("/api/missions/demo/compare/webfake", headers=who(A))).json()
    assert j["mine_run"] is None and "outputs" not in j
    await c.put("/api/tools/webfake/cases/ex_square.yaml", json={"yaml": CASE}, headers=who(A))
    assert [r["id"] for r in await _runs(c, A)] == [RUN]
    # my own run is listed first, the example's after it
    rr = await c.post("/api/tools/webfake/runs", json={"source": "case", "name": "ex_square.yaml"}, headers=who(A))
    mine = (await rr.json())["id"]
    await wait_run(c, A, "webfake", mine)
    assert [r["id"] for r in await _runs(c, A)] == [mine, RUN]
    # deleting the example run forgets the link and leaves the package alone
    assert (await (await c.delete(f"/api/tools/webfake/runs/{RUN}", headers=who(A))).json())["deleted"] is True
    assert [r["id"] for r in await _runs(c, A)] == [mine]
    await c.post("/api/missions/demo/load", json={"tool": "webfake"}, headers=who(A))
    assert [r["id"] for r in await _runs(c, A)] == [mine, RUN]
    r = await c.post("/api/missions/demo/clear", json={"tool": "webfake", "confirm": "webfake"}, headers=who(A))
    assert (await r.json())["deleted_runs"] == 1 and await _runs(c, A) == []
    assert not list(mcfg.data_dir.glob("ws/*/links/webfake.json"))
    assert _snapshot(root) == before


async def test_a_forged_link_serves_nothing(mcfg, make_client):
    import json
    c = await make_client(mcfg)
    await c.put("/api/tools/webfake/cases/other.yaml", json={"yaml": CASE}, headers=who(A))
    (ws,) = mcfg.data_dir.glob("ws/*")
    links = ws / "links"
    links.mkdir()
    sha = worked._sha(CASE)
    for doc in ({"other.yaml": {"mission": "demo", "run": RUN, "sha": sha}},           # not the run's case name
                {"ex_square.yaml": {"mission": "demo", "run": RUN, "sha": sha}},       # no such case of mine
                {"other.yaml": {"mission": "../demo", "run": RUN, "sha": sha}},
                {"other.yaml": {"mission": "demo", "run": "../../runs/webfake/" + RUN, "sha": sha}},
                ["not", "a", "mapping"]):
        (links / "webfake.json").write_text(json.dumps(doc))
        assert await _runs(c, A) == []
        assert (await c.get(f"/api/tools/webfake/runs/{RUN}", headers=who(A))).status == 404
        assert (await c.get(f"/api/tools/webfake/runs/{RUN}/files/webfake_square.png", headers=who(A))).status == 404


# ---------------------------------------------------------------- compare
async def test_compare_inputs_and_outputs(mcfg, make_client):
    c = await make_client(mcfg)
    html = await (await c.get("/webfake/compare", headers=who(A))).text()
    assert "You have no case for this tool yet" in html and 'class="wx-actions"' in html
    await c.put("/api/tools/webfake/cases/mine.yaml", json={"yaml": "schema: c2o.webfake.square/1\ntitle: Mine\nx: 4\n"},
                headers=who(A))
    j = await (await c.get("/api/missions/demo/compare/webfake", headers=who(A))).json()
    assert j["mine"] == "mine.yaml" and j["example"] == "cases/webfake/ex_square.yaml"
    st = {r["path"]: r["status"] for r in j["inputs"]}
    assert st == {"schema": "same", "title": "differs", "x": "differs", "limit": "only_example"}
    assert "outputs" not in j and j["mine_run"] is None
    html = await (await c.get("/webfake/compare?mine=mine.yaml", headers=who(A))).text()
    assert html.count("<h1") == 1 and '<label for="cmp-mine">' in html and '<label for="cmp-ex">' in html
    assert "Run mine.yaml to compare outputs." in html
    assert 'data-label="Mine"' in html and "Only in the example" in html and "≠" in html
    rr = await c.post("/api/tools/webfake/runs", json={"source": "case", "name": "mine.yaml"}, headers=who(A))
    await wait_run(c, A, "webfake", (await rr.json())["id"])
    j = await (await c.get("/api/missions/demo/compare/webfake?mine=mine.yaml", headers=who(A))).json()
    out = {r["path"]: r for r in j["outputs"]}
    assert out["y"]["status"] == "unit"              # mine "16.0" with no unit, example "9.0 m"
    assert j["checks"] == [{"path": "y below 100", "mine": True, "example": True, "status": "same"}]
    only = await (await c.get("/webfake/compare?mine=mine.yaml&only=diff", headers=who(A))).text()
    assert "<code>schema</code>" not in only and "<code>x</code>" in only
    fr = await (await c.get("/webfake/compare?mine=mine.yaml&lang=fr", headers=who(A))).text()
    assert "Seulement dans l&#x27;exemple" in fr and '<html lang="fr">' in fr


async def test_compare_is_confined_to_my_workspace(mcfg, make_client):
    c = await make_client(mcfg)
    await c.put("/api/tools/webfake/cases/secret.yaml", json={"yaml": "schema: c2o.webfake.square/1\nx: 7\n"},
                headers=who(B))
    j = await (await c.get("/api/missions/demo/compare/webfake?mine=secret.yaml", headers=who(A))).json()
    assert j["mine"] is None and "mine_yaml" not in j and j["mine_cases"] == []
    assert (await c.get("/api/missions/demo/compare/webfake?mine=../x.yaml", headers=who(A))).status == 400
    j = await (await c.get("/api/missions/demo/compare/webfake?example=../../mission.yaml", headers=who(A))).json()
    assert j["example"] == "cases/webfake/ex_square.yaml"
    html = await (await c.get("/webfake/compare?mine=secret.yaml", headers=who(A))).text()
    assert "x: 7" not in html
    assert (await c.get("/api/missions/demo/compare/elsewhere", headers=who(A))).status == 400


async def test_compare_chart_hook(mcfg, make_client, monkeypatch):
    import c2o_web.views as views
    calls = []

    def hook(tool, mine, example, lang):
        calls.append((tool, lang))
        return [{"id": "x", "title": "view.axis.time_min", "x": {"label": "view.axis.time_min", "scale": "linear"},
                 "y": {"label": "view.axis.temp_c", "scale": "linear"},
                 "series": [{"name": "mine", "x": [0, 1], "y": [1, 2]}, {"name": "example", "x": [0, 1], "y": [1, 3]}]}]
    monkeypatch.setattr(views, "compare_charts", hook, raising=False)
    c = await make_client(mcfg)
    await c.post("/api/missions/demo/load", json={"tool": "webfake"}, headers=who(A))
    rr = await c.post("/api/tools/webfake/runs", json={"source": "case", "name": "ex_square.yaml"}, headers=who(A))
    await wait_run(c, A, "webfake", (await rr.json())["id"])
    j = await (await c.get("/api/missions/demo/compare/webfake", headers=who(A))).json()
    assert calls == [("webfake", "en")] and j["charts"]["overlay"][0]["id"] == "x"
    assert all(r["status"] == "same" for r in j["inputs"])
    html = await (await c.get("/webfake/compare", headers=who(A))).text()
    assert 'class="wx-charts" data-charts=' in html and "/static/chart.js" in html


# ---------------------------------------------------------------- comparison maths
def test_quantities_and_flatten():
    assert compare.quantity("513 km") == (513.0, "km") and compare.quantity(-1.5e3) == (-1500.0, "")
    assert compare.quantity("-15 degC") == (-15.0, "degC") and compare.quantity("abc") is None
    assert compare.quantity(True) is None
    assert compare.quantity("5566.41 1/yr") == (5566.41, "1/yr") and compare.quantity("513km") == (513.0, "km")
    assert compare.quantity("3 4") is None and compare.quantity("1.5e3 m") == (1500.0, "m")
    f = compare.flatten({"nodes": [{"name": "battery", "mass": 1}, {"name": "obc", "mass": 2}], "l": [1, 2],
                         "e": {}, "ref": {"eosat1": "orbit.yaml:altitude_km"}})
    assert f == {"nodes[battery].name": "battery", "nodes[battery].mass": 1, "nodes[obc].name": "obc",
                 "nodes[obc].mass": 2, "l": [1, 2], "e": {}, "ref.eosat1": "orbit.yaml:altitude_km"}
    assert compare.flatten({"m": [[1, 2], [3]]}) == {"m[0]": [1, 2], "m[1]": [3]}
    rows = compare.diff_docs({"drop": ["a", "b"]}, {"drop": ["a", "c"]})
    assert rows[0]["status"] == "differs" and rows[0]["mine"] == "[a, b]"


def test_tolerance_and_units():
    rows = compare.diff_docs({"a": "100 km", "b": 1.0, "c": "5 kg", "d": "x", "m": 1},
                             {"a": "100.5 km", "b": 1.2, "c": "5 g", "d": "x", "e": 2}, rel_tol=0.01)
    st = {r["path"]: r["status"] for r in rows}
    assert st == {"a": "close", "b": "differs", "c": "unit", "d": "same", "e": "only_example", "m": "only_mine"}
    b = next(r for r in rows if r["path"] == "b")
    assert b["delta"] == pytest.approx(-0.2) and b["rel"] == pytest.approx(-0.2 / 1.2)
    assert compare.diff_docs({"seeded_from": [1], "x": 1}, {"x": 1}) == [
        {"path": "x", "mine": "1", "example": "1", "status": "same", "delta": 0.0, "rel": 0.0, "unit": ""}]
    assert compare.counts(rows)["close"] == 1


def test_output_rows_from_numbers():
    mine = {"numbers": {"head": ["Label", "Value", "Unit"], "rows": [["P", "45.1", "W"], ["T", "20", "degC"]]},
            "scalars": {"n": 3}}
    ex = {"numbers": {"head": ["Label", "Value", "Unit"], "rows": [["P", "45.3", "W"], ["T", "25", "degC"]]}}
    st = {r["path"]: r["status"] for r in compare.diff_outputs(mine, ex)}
    assert st == {"P": "close", "T": "differs", "n": "only_mine"}


def test_store_tolerates_absence_and_rejects_bad_ids(tmp_path):
    s = worked.MissionStore(tmp_path / "none")
    assert s.all() == [] and s.get("demo") is None and s.for_tool("webfake") is None
    make_package(tmp_path / "m")
    s = worked.MissionStore(tmp_path / "m")
    assert s.get("demo").id == "demo" and s.get("../m/demo") is None and s.get("") is None
    assert s.for_tool("webfake").id == "demo" and s.for_tool("webfake", "other") is None
