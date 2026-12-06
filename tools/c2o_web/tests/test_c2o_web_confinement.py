"""A case cannot read or write outside its workspace, and names never become paths."""
import json
import re
import os
import time
from pathlib import Path

import pytest

from c2o_web import runner, workspace
from c2o_web_testlib import wait_run, who

A, B = "alice@c2o.live", "bob@c2o.live"


@pytest.mark.parametrize("name", ["../x.yaml", "..%2Fx.yaml", "a/b.yaml", ".hidden.yaml", "x y.yaml",
                                  "%2Fetc%2Fpasswd", "a..yaml"])
async def test_bad_case_names_are_refused(cfg, make_client, name):
    c = await make_client(cfg)
    r = await c.put(f"/api/tools/webfake/cases/{name}", json={"yaml": "schema: c2o.webfake.square/1\nx: 1\n"},
                    headers=who(A))
    assert r.status in (400, 404)
    assert not list((cfg.data_dir).rglob("x.yaml")) and not list(cfg.data_dir.rglob("passwd"))


async def test_bad_run_ids_files_and_examples(cfg, make_client):
    c = await make_client(cfg)
    for url in ("/api/tools/webfake/runs/..%2F..", "/api/tools/webfake/runs/123/download",
                "/api/tools/webfake/examples/../../pyproject.toml",
                "/api/tools/webfake/examples/..%2F..%2Fsrc%2Fc2o_webfake%2Fcli.py",
                "/api/tools/nosuch/cases"):
        assert (await c.get(url, headers=who(A))).status in (400, 404), url
    r = await c.post("/api/tools/webfake/runs", json={"source": "example", "name": "square_small.yaml"}, headers=who(A))
    rid = (await r.json())["id"]
    await wait_run(c, A, "webfake", rid)
    for name in ("..%2Fspec.json", "..%2F..%2F..%2Fmeta.json", ".", "%2Fetc%2Fpasswd"):
        assert (await c.get(f"/api/tools/webfake/runs/{rid}/files/{name}", headers=who(A))).status in (400, 404), name
    assert (await c.get(f"/api/tools/webfake/runs/{rid}/files/square_result.md", headers=who(A))).status == 200


@pytest.mark.parametrize("value", ["/etc/passwd", "../../other.yaml", "~/x", "C:\\x", "sub/../../x"])
def test_lexical_check_refuses_paths(value):
    _doc, problems = runner.check_case_text(f"schema: c2o.thermnet.orbit/1\nnetwork: {json.dumps(value)}\n")
    assert [p["key"] for p in problems] == ["err.path"]


def test_lexical_check_allows_ordinary_text():
    _doc, problems = runner.check_case_text(
        "schema: c2o.x.y/1\nnetwork: my_net.yaml\nnote: limits -10 .. +50 C, see a/b\n"
        "ref: {eosat1: subsystems/tcs.yaml:network.nodes}\n")
    assert problems == []


async def test_path_in_case_refused_before_running(cfg, make_client):
    c = await make_client(cfg)
    text = "schema: c2o.webfake.probe/1\nread_file: /etc/passwd\n"
    assert (await c.put("/api/tools/webfake/cases/p.yaml", json={"yaml": text}, headers=who(A))).status == 200
    r = await c.post("/api/tools/webfake/runs", json={"source": "case", "name": "p.yaml"}, headers=who(A))
    assert r.status == 400
    assert (await r.json())["problems"][0]["key"] == "err.path"


async def _probe(c, email, text):
    assert (await c.put("/api/tools/webfake/cases/probe.yaml", json={"yaml": text}, headers=who(email))).status == 200
    r = await c.post("/api/tools/webfake/runs", json={"source": "case", "name": "probe.yaml"}, headers=who(email))
    assert r.status == 202, await r.text()
    return await wait_run(c, email, "webfake", (await r.json())["id"])


async def test_tool_cannot_read_another_workspace(cfg, make_client):
    """The fake tool builds '../../..' itself (the lexical check cannot see it): the sandbox refuses."""
    c = await make_client(cfg)
    await c.put("/api/tools/webfake/cases/secret.yaml",
                json={"yaml": "schema: c2o.webfake.square/1\nx: 1\nnote: BOB-SECRET\n"}, headers=who(B))
    bob = workspace.Workspace(cfg.data_dir, B).root
    # from <ws>/runs/webfake/<id>/ (the run's working folder) up to data/ws, then into bob's
    rel = os.path.relpath(bob / "cases" / "webfake" / "secret.yaml", cfg.data_dir / "ws")
    res = await _probe(c, A, f"schema: c2o.webfake.probe/1\nread_up: 4\nread_file: {rel}\n")
    assert res["status"]["state"] == "done"
    [chk] = res["checks"]
    assert chk["name"] == "read" and chk["passed"] is False and "PermissionError" in chk["detail"]
    assert "BOB-SECRET" not in json.dumps(res)


async def test_tool_cannot_read_system_files(cfg, make_client):
    c = await make_client(cfg)
    depth = len(Path(cfg.data_dir).resolve().parts) + 6
    res = await _probe(c, A, f"schema: c2o.webfake.probe/1\nread_up: {depth}\nread_file: etc/hostname\n")
    assert res["checks"][0]["passed"] is False


async def test_tool_cannot_write_outside_its_run(cfg, make_client):
    c = await make_client(cfg)
    res = await _probe(c, A, "schema: c2o.webfake.probe/1\nwrite_up: 3\nwrite_file: planted.txt\n")
    assert res["checks"][0]["passed"] is False
    assert not list(cfg.data_dir.rglob("planted.txt"))
    # inside its own run folder it may write
    res = await _probe(c, A, "schema: c2o.webfake.probe/1\nwrite_file: mine.txt\n")
    assert res["checks"][0]["passed"] is True


async def test_tool_cannot_start_processes(cfg, make_client):
    c = await make_client(cfg)
    res = await _probe(c, A, "schema: c2o.webfake.probe/1\nspawn: true\n")
    assert res["checks"][0]["passed"] is False


async def test_timeout_kills_the_run(cfg, make_client):
    cfg.run_timeout_s = 2
    c = await make_client(cfg)
    await c.put("/api/tools/webfake/cases/slow.yaml", json={"yaml": "schema: c2o.webfake.square/1\nx: 1\nsleep: 30\n"},
                headers=who(A))
    t0 = time.monotonic()
    r = await c.post("/api/tools/webfake/runs", json={"source": "case", "name": "slow.yaml"}, headers=who(A))
    rid = (await r.json())["id"]
    # one run at a time per person
    r2 = await c.post("/api/tools/webfake/runs", json={"source": "example", "name": "square_small.yaml"}, headers=who(A))
    assert r2.status == 429
    res = await wait_run(c, A, "webfake", rid)
    assert res["status"]["state"] == "timeout" and time.monotonic() - t0 < 15


def test_retention_purge(tmp_path):
    now = time.time()
    old = workspace.Workspace(tmp_path, "old@c2o.live")
    old.write_case("webfake", "a.yaml", "x: 1\n", 50)
    meta = json.loads((old.root / "meta.json").read_text())
    meta["last_write"] = now - 200 * 3600
    (old.root / "meta.json").write_text(json.dumps(meta))
    cur = workspace.Workspace(tmp_path, "cur@c2o.live")
    cur.write_case("webfake", "b.yaml", "x: 1\n", 50)
    stale = cur.runs_dir("webfake") / f"{int(now - 50 * 3600):010d}-abcdefabcdef"
    fresh = cur.runs_dir("webfake") / f"{int(now - 3600):010d}-abcdefabcdef"
    stale.mkdir(parents=True)
    fresh.mkdir(parents=True)
    stats = workspace.purge(tmp_path, retention_h=168, run_retention_h=48, max_age_h=720, now=now)
    assert stats["workspaces_deleted"] == 1 and stats["runs_deleted"] == 1
    assert not old.root.exists() and cur.root.exists() and fresh.exists() and not stale.exists()


def test_quota(tmp_path):
    w = workspace.Workspace(tmp_path, "q@c2o.live")
    with pytest.raises(workspace.WorkspaceError) as exc:
        w.write_case("webfake", "a.yaml", "x" * 200_000, 0)
    assert exc.value.key == "err.quota"


# ---------------------------------------------------------------- network, children, declared inputs
REPO = Path(__file__).resolve().parents[3]


async def _probe_tool(cfg, make_client, web, text, email=A):
    """Run a probe case with the fake tool declaring ``web`` (as [tool.c2o_web] would)."""
    from conftest import fake_tools
    tools = fake_tools()
    tools["webfake"].web = {"loopback": False, "child_modules": [], "read": [], "inputs": [], **web}
    c = await make_client(cfg, tools)
    res = await _probe(c, email, text)
    return {ch["name"]: ch for ch in res["checks"]}, res


async def test_default_sandbox_refuses_every_socket_and_lookup(cfg, make_client):
    chk, _ = await _probe_tool(cfg, make_client, {}, "schema: c2o.webfake.probe/1\nconnect: '127.0.0.1:9'\n"
                               "bind: 127.0.0.1\nlookup: example.com\nunix: var/run/docker.sock\n")
    for name in ("connect", "bind", "lookup", "gethostbyname", "unix"):
        assert chk[name]["passed"] is False and "PermissionError" in chk[name]["detail"], name


async def test_loopback_tool_reaches_loopback_only(cfg, make_client):
    web = {"loopback": True}
    chk, _ = await _probe_tool(cfg, make_client, web, "schema: c2o.webfake.probe/1\nconnect: '127.0.0.1:9'\n"
                               "bind: 127.3.4.5\n")
    assert chk["connect"]["passed"] and chk["bind"]["passed"]           # closed port: refused by the OS, not by us
    for target in ("192.0.2.1:53", "10.0.0.1:80", "[::ffff:8.8.8.8]:53"):
        chk, _ = await _probe_tool(cfg, make_client, web, f"schema: c2o.webfake.probe/1\nconnect: '{target}'\n")
        assert chk["connect"]["passed"] is False and "PermissionError" in chk["connect"]["detail"], target
    chk, _ = await _probe_tool(cfg, make_client, web, "schema: c2o.webfake.probe/1\nbind: 0.0.0.0\n"
                               "lookup: example.com\nunix: var/run/docker.sock\n")
    for name in ("bind", "lookup", "gethostbyname", "unix"):
        assert chk[name]["passed"] is False, name


async def test_declared_child_runs_in_the_same_sandbox(cfg, make_client):
    web = {"loopback": True, "child_modules": ["c2o_webfake.child"]}
    chk, res = await _probe_tool(cfg, make_client, web, "schema: c2o.webfake.probe/1\nchild: c2o_webfake.child\n"
                                 "spawn_python: true\nspawn: true\n")
    assert chk["child"]["passed"], chk["child"]
    # other commands stay refused, even with a child module declared
    assert chk["spawn_python"]["passed"] is False and chk["spawn"]["passed"] is False
    run = sorted((cfg.data_dir / "ws").rglob("web_result.json"))[-1]
    child = json.loads(json.loads(run.read_text())["result"]["child"])
    assert child == {"read_etc": "refused", "write_up": "refused", "connect_out": "refused",
                     "connect_loop": "allowed:ConnectionRefusedError", "spawn": "refused"}, child
    assert not list(cfg.data_dir.rglob("planted_by_child.txt"))


async def test_undeclared_module_is_not_started(cfg, make_client):
    chk, _ = await _probe_tool(cfg, make_client, {"child_modules": ["c2o_webfake.other"]},
                               "schema: c2o.webfake.probe/1\nchild: c2o_webfake.child\n")
    assert chk["child"]["passed"] is False and "PermissionError" in chk["child"]["detail"]


@pytest.mark.skipif(not (REPO / "design" / "configs" / "reliability_rates.yaml").is_file(), reason="no rate table")
async def test_declared_input_is_copied_and_the_case_points_at_it(cfg, make_client):
    rel = "../../../../design/configs/reliability_rates.yaml"
    # without the declaration the repository file stays out of reach
    chk, _ = await _probe_tool(cfg, make_client, {}, "schema: c2o.webfake.probe/1\nrates: reliability_rates.yaml\n")
    assert "FileNotFoundError" in chk["rates"]["detail"]
    web = {"inputs": [{"path": "design/configs/reliability_rates.yaml", "key": "rates"}]}
    chk, _ = await _probe_tool(cfg, make_client, web, "schema: c2o.webfake.probe/1\nrates: reliability_rates.yaml\n")
    assert re.fullmatch(r"allowed: \d+", chk["rates"]["detail"]), chk["rates"]
    from c2o_web import registry
    from conftest import fake_tools
    t = fake_tools()["webfake"]
    t.web = web
    text = f"schema: c2o.x/1\nrates: {rel}   # shared table\nother_rates: {rel}\n"
    out = registry.localise_inputs(t, text)
    assert out.splitlines()[1] == "rates: reliability_rates.yaml   # shared table"
    assert out.splitlines()[2].endswith(rel)                           # only the declared key
    assert runner.check_case_text(out.replace(f"other_rates: {rel}\n", ""))[1] == []


def test_web_options_read_only_the_known_safe_shapes(tmp_path):
    from c2o_web import registry
    (tmp_path / "pyproject.toml").write_text(
        '[tool.c2o_web]\nloopback = "yes"\nchild_modules = ["ok.mod", "bad mod", "x;rm"]\n'
        'read = ["sim/packages", "../etc", "/etc"]\n'
        'inputs = [{path = "design/a.yaml", key = "rates"}, {path = "../x.yaml", key = "k"}, {path = "a.yaml", key = "A B"}]\n'
        'network = "any"\n', encoding="utf-8")
    w = registry.web_options(tmp_path)
    assert w == {"loopback": False, "child_modules": ["ok.mod"], "read": ["sim/packages"],
                 "inputs": [{"path": "design/a.yaml", "key": "rates"}]}
    assert registry.web_options(tmp_path / "missing") == {"loopback": False, "child_modules": [], "read": [], "inputs": []}


def test_declared_inputs_without_a_key_localise_list_items_and_flow_lists():
    from c2o_web import registry
    from conftest import fake_tools
    t = fake_tools()["webfake"]
    t.web = {"inputs": [{"path": "tools/se_trace/examples/eosat1/budgets/eosat1_mass.yaml", "key": None},
                        {"path": "tools/se_trace/examples/eosat1/evidence/eosat1_evidence.yaml", "key": None}]}
    text = ("budgets:\n  - ../../../../se_trace/examples/eosat1/budgets/eosat1_mass.yaml\n"
            "  - ../other/budgets/eosat1_power.yaml\n"
            "evidence: [../../../../se_trace/examples/eosat1/evidence/eosat1_evidence.yaml]\n"
            "note: see budgets/eosat1_mass.yaml in the book\n")
    out = registry.localise_inputs(t, text).splitlines()
    assert out[1] == "  - eosat1_mass.yaml" and out[2].endswith("eosat1_power.yaml") and ".." in out[2]
    assert out[3] == "evidence: [eosat1_evidence.yaml]"
    assert out[4] == "note: see budgets/eosat1_mass.yaml in the book"      # prose stays as written
