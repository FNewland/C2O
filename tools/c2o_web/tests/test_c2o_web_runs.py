"""Running examples and cases, reading the result, editor round trip, discovery, catalogues."""
import importlib.util
import io
import re
import zipfile

import pytest
import yaml

from c2o_web import i18n, mdrender, registry
from c2o_web_testlib import wait_run, who

A = "alice@c2o.live"


async def test_example_run_shows_checks_numbers_figures(cfg, make_client):
    c = await make_client(cfg)
    j = await (await c.get("/api/tools/webfake", headers=who(A))).json()
    assert [ct["schema"] for ct in j["case_types"]] == ["c2o.webfake.probe/1", "c2o.webfake.square/1"]
    sq = [ct for ct in j["case_types"] if ct["kind"] == "square"][0]
    assert sorted(sq["examples"]) == ["square_small.yaml", "sub/square_big.yaml"]
    assert {"x", "limit", "sleep", "boom"} <= set(sq["keys"])          # from SQUARE_KEYS (describe)
    r = await c.post("/api/tools/webfake/runs", json={"source": "example", "name": "sub/square_big.yaml"},
                     headers=who(A))
    assert r.status == 202
    res = await wait_run(c, A, "webfake", (await r.json())["id"])
    assert res["status"]["state"] == "done" and res["exit_code"] == 1 and res["passed"] is False
    assert res["checks"] == [{"name": "y below 100", "passed": False, "detail": "y = 900"}]
    assert res["numbers"]["head"] == ["Label", "Value", "Unit"] and res["numbers"]["rows"] == [["y", "900.0", "-"]]
    assert res["figures"] == ["webfake_square.png"]
    assert "<h3>A big square" in res["markdown_html"]
    rid = res["status"] and (await (await c.get("/api/tools/webfake/runs", headers=who(A))).json())["runs"][0]["id"]
    f = await c.get(f"/api/tools/webfake/runs/{rid}/files/webfake_square.png", headers=who(A))
    assert f.status == 200 and f.content_type == "image/png"
    z = await c.get(f"/api/tools/webfake/runs/{rid}/download", headers=who(A))
    names = zipfile.ZipFile(io.BytesIO(await z.read())).namelist()
    assert "case/square_big.yaml" in names and "results/square_result.md" in names and "results/NUMBERS.md" in names


async def test_saved_case_round_trip_and_escaping(cfg, make_client):
    c = await make_client(cfg)
    text = "schema: c2o.webfake.square/1\ntitle: '<script>alert(1)</script>'\nx: 2\n"
    p = await (await c.post("/api/tools/webfake/parse", json={"yaml": text}, headers=who(A))).json()
    assert p["problems"] == [] and p["data"]["x"] == 2
    d = await (await c.post("/api/yaml/dump", json={"data": p["data"]}, headers=who(A))).json()
    assert yaml.safe_load(d["yaml"]) == p["data"]
    bad = await (await c.post("/api/tools/webfake/parse", json={"yaml": "schema: c2o.webfake.square/1\nzz: 1\n"},
                              headers=who(A))).json()
    assert [x["key"] for x in bad["problems"]] == ["err.unknown_key"]
    assert (await c.put("/api/tools/webfake/cases/t.yaml", json={"yaml": text}, headers=who(A))).status == 200
    r = await c.post("/api/tools/webfake/runs", json={"source": "case", "name": "t.yaml"}, headers=who(A))
    res = await wait_run(c, A, "webfake", (await r.json())["id"])
    assert res["passed"] is True
    assert "<script>" not in res["markdown_html"] and "&lt;script&gt;" in res["markdown_html"]


async def test_case_error_is_reported_not_crashed(cfg, make_client):
    c = await make_client(cfg)
    await c.put("/api/tools/webfake/cases/b.yaml", json={"yaml": "schema: c2o.webfake.square/1\nx: 1\nboom: true\n"},
                headers=who(A))
    r = await c.post("/api/tools/webfake/runs", json={"source": "case", "name": "b.yaml"}, headers=who(A))
    res = await wait_run(c, A, "webfake", (await r.json())["id"])
    assert res["status"]["state"] == "failed" and "boom requested" in res["error"]


async def test_pages_are_bilingual_and_accessible_shells(cfg, make_client):
    c = await make_client(cfg)
    en = await (await c.get("/webfake", headers=who(A))).text()
    fr = await (await c.get("/webfake?lang=fr", headers=who(A))).text()
    assert '<html lang="en">' in en and '<html lang="fr">' in fr
    assert "Partir d&#x27;un exemple EOSAT-1" in fr and 'class="skip" href="#main"' in fr
    for html in (en, fr):
        assert not re.search(r"<script(?![^>]*\bsrc=)(?![^>]*application/json)", html)   # CSP: no inline code
        assert html.count("<h1") == 1
    r = await c.get("/webfake", headers=who(A))
    assert "script-src 'self'" in r.headers["Content-Security-Policy"]
    assert (await c.get("/web-fake", headers=who(A), allow_redirects=False)).status == 404
    assert (await c.get("/webfake/", headers=who(A), allow_redirects=False)).status == 301


def test_french_catalogue_is_complete():
    assert i18n.status()["fr"] == []
    en, fr = i18n.catalogue("en"), i18n.catalogue("fr")
    assert set(fr) == set(en)
    for k in en:
        assert fr[k].strip(), k
        assert set(re.findall(r"{(\w+)}", en[k])) == set(re.findall(r"{(\w+)}", fr[k])), k


def test_every_key_used_in_code_is_in_the_catalogue():
    from pathlib import Path
    src = Path(registry.__file__).parent
    text = "".join(p.read_text() for p in list(src.glob("*.py")) + list((src / "static").glob("*.js")))
    used = set(re.findall(r"""(?:\bT|_t\(request,|i18n\.t)\(?\s*["']([a-z_0-9]+\.[a-z_0-9.]+)["']""", text))
    used |= set(re.findall(r'"((?:view|err|auth)\.[a-z_0-9.]+)"', text))
    missing = sorted(k for k in used if k not in i18n.catalogue("en") and not k.endswith((".js", ".json", ".py")))
    assert missing == []


def test_markdown_renderer_is_safe():
    out = mdrender.render("# T <b>\n\n| a | b |\n|---|---|\n| <i>x</i> | **y** |\n\n- `c<d>`\n\n```\n<script>\n```\n")
    assert "<b>" not in out and "<i>" not in out and "<script>" not in out
    assert "<h3>T &lt;b&gt;</h3>" in out and "<strong>y</strong>" in out and '<th scope="col">' in out


def test_discovery_of_installed_tools():
    tools = registry.discover()
    assert "core" not in tools and "web" not in tools
    if importlib.util.find_spec("c2o_thermnet") is None:
        pytest.skip("c2o-thermnet not installed")
    t = tools["thermnet"]
    assert t.cli_module == "c2o_thermnet.cli" and "eosat1_h4_single_node.yaml" in t.examples
    assert t.stage == "subsystems" and "testlevels" in t.feeds


@pytest.mark.skipif(importlib.util.find_spec("c2o_thermnet") is None, reason="c2o-thermnet not installed")
async def test_real_thermnet_example_with_its_custom_view(tmp_path, make_client):
    from c2o_web.config import Config
    cfg = Config(data_dir=tmp_path / "d", auth="iap-header", run_timeout_s=120)
    c = await make_client(cfg, tools={"thermnet": registry.discover({"thermnet"})["thermnet"]})
    r = await c.post("/api/tools/thermnet/runs", json={"source": "example", "name": "eosat1_h4_single_node.yaml",
                                                       "lang": "fr"}, headers=who(A))
    res = await wait_run(c, A, "thermnet", (await r.json())["id"], timeout=150)
    assert res["status"]["state"] == "done" and res["passed"] is True, res.get("error")
    chart = res["view"]["charts"][0]
    assert chart["id"] == "thermnet-nodes" and chart["series"][0]["name"] == "body"
    assert chart["bands"], "eclipse spans expected"
    assert len(res["checks"]) >= 5 and res["numbers"]["rows"]


async def test_mission_context_hooks(cfg, make_client):
    """context / seeded_from are stored, shown, stripped from the tool's copy, not enforced."""
    c = await make_client(cfg)
    text = ("schema: c2o.webfake.square/1\nx: 2\n"
            "context: {phase: B, element: EOSAT-1 > EPS > battery, baseline: PDR-2}\n"
            "seeded_from:\n  - {tool: thermnet, case: hot.yaml, output: battery.max_c, value: 31.2}\n")
    p = await (await c.post("/api/tools/webfake/parse", json={"yaml": text}, headers=who(A))).json()
    assert p["problems"] == []
    assert (await c.put("/api/tools/webfake/cases/ctx.yaml", json={"yaml": text}, headers=who(A))).status == 200
    assert "seeded_from" in (await (await c.get("/api/tools/webfake/cases/ctx.yaml", headers=who(A))).json())["yaml"]
    r = await c.post("/api/tools/webfake/runs", json={"source": "case", "name": "ctx.yaml"}, headers=who(A))
    res = await wait_run(c, A, "webfake", (await r.json())["id"])
    assert res["status"]["state"] == "done" and res["passed"] is True       # the fake tool refuses unknown keys
    assert res["status"]["context"] == {"phase": "B", "element": "EOSAT-1 > EPS > battery", "baseline": "PDR-2"}
    assert res["status"]["seeded_from"][0]["value"] == 31.2
    for url in ("/", "/webfake", "/admin"):
        html = await (await c.get(url, headers=who(A))).text()
        assert html.count('data-slot="mission-context"') == 1, url
