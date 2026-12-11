"""deploy/gcp/controller/main.py (the Cloud Run function) and the welcome page's agent, with
fake Google and simulator calls and a fake clock."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

from c2o_registry import agent as agent_mod, fixture, store as store_mod, tz

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("_ctl_main", ROOT / "deploy" / "gcp" / "controller" / "main.py")
main = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = main
spec.loader.exec_module(main)
FIX = json.loads((ROOT / "shared" / "registry_fixture.json").read_text(encoding="utf-8"))
TT = {"c2o_registry": 1, "kind": "timetable", "rev": 4, "time_zone": FIX["time_zone"], "slots": FIX["timetable"]["slots"]}


class FakeGoogle:
    def __init__(self, vms, files):
        self.vms, self.files, self.calls, self.writes = dict(vms), dict(files), [], {}

    def status(self, name):
        return self.vms.get(name, "NONE")

    def act(self, name, what, current):
        self.calls.append((name, what))
        self.vms[name] = "RUNNING" if what == "start" else "TERMINATED"

    def read(self, bucket, name):
        return self.files.get((bucket, name))

    def write(self, bucket, name, data, ctype, cache="no-store"):
        self.writes[(bucket, name)] = data
        if name.endswith(".json"):
            self.files[(bucket, name)] = json.loads(data)


def cfg():
    c = main.cfg_from_env({})
    c.update(project="p", zone="z", control_bucket="ctl", site_bucket="site")
    return c


def test_function_starts_for_a_slot_writes_status_and_the_asleep_page_once():
    g = FakeGoogle({"c2o-ground-vm": "TERMINATED", "c2o-sim-vm": "TERMINATED", "c2o-voice-vm": "TERMINATED"},
                   {("ctl", "timetable.json"): TT})
    st = main.run_once(g, tz.parse("2027-03-22T21:20:00Z"), cfg())
    assert sorted(g.calls) == [("c2o-ground-vm", "start"), ("c2o-sim-vm", "start"), ("c2o-voice-vm", "start")]
    assert g.files[("ctl", "status.json")]["timetable_rev"] == 4
    page = g.writes[("site", "asleep/index.html")].decode()
    # 17:20 in Toronto: the week 10 session is still the next one; the draft practice slot never shows
    assert "Monday 22 March, 17:30 to 20:30" in page and "lundi 22 mars" in page and "31 March" not in page
    g.writes.clear()
    main.run_once(g, tz.parse("2027-03-22T21:25:00Z"), cfg())
    assert ("site", "asleep/index.html") not in g.writes                      # unchanged: not rewritten
    assert g.calls[3:] == []


def test_function_honours_overrides_and_survives_errors():
    files = {("ctl", "timetable.json"): TT,
             ("ctl", "override.json"): {"down": {"until": "2027-03-23T00:40:00Z"}, "extend": {"until": "x"}},
             ("ctl", "control.json"): {"session": {"running": False}}}
    g = FakeGoogle({"c2o-ground-vm": "RUNNING", "c2o-sim-vm": "RUNNING", "c2o-voice-vm": "RUNNING"}, files)
    main.run_once(g, tz.parse("2027-03-22T22:00:00Z"), cfg())
    assert sorted(w for _, w in g.calls) == ["stop", "stop", "stop"]

    class Broken(FakeGoogle):
        def act(self, name, what, current):
            raise RuntimeError("quota")
    b = Broken({"c2o-ground-vm": "TERMINATED"}, {("ctl", "timetable.json"): {"slots": [{"bad": 1}]}})
    st = main.run_once(b, tz.parse("2027-03-22T22:00:00Z"), cfg())
    assert any(w["code"] == "bad-timetable" for w in st["warnings"])


def test_function_dry_run_from_files(tmp_path, capsys):
    f = tmp_path / "t.json"
    f.write_text(json.dumps(TT))
    main.main(["--dry-run", "--timetable", str(f), "--now", "2027-01-11T22:20:00Z"])
    out = json.loads(capsys.readouterr().out)
    assert out["actions"] == [["ground", "start"]] and out["done"] == [["ground", "start", "dry-run"]]


class FakeHttp:
    def __init__(self):
        self.calls = []
        self.bucket = {}

    async def request(self, method, url, *, headers=None, data=None, json_body=None):
        self.calls.append((method, url, json_body, dict(headers or {})))
        if "metadata" in url:
            return 200, json.dumps({"access_token": "t", "expires_in": 3600}).encode()
        if "storage.googleapis.com/upload" in url:
            self.bucket[url.split("name=")[1]] = json.loads(data)
            return 200, b"{}"
        if "storage.googleapis.com" in url:
            name = url.split("/o/")[1].split("?")[0]
            if name == "status.json":
                return 200, json.dumps({"at": "2027-03-22T21:35:00Z", "wanted": {"ground": "on"}}).encode()
            return 404, b""
        if url.endswith("/api/breakpoints"):
            return 200, json.dumps([{"name": "card-LEOP-001"}, {"name": "garnet-session"}]).encode()
        return 200, b'{"status": "loaded"}'

    async def close(self):
        pass


def _store(tmp_path):
    st = store_mod.Store(tmp_path / "reg")
    doc = fixture.build_fixture(examples=False)
    st._write(f"classes/{fixture.CLASS_ID}.json", dict(doc["classes"][0], c2o_registry=1, kind="class", rev=1))
    st._write("timetable.json", TT)
    return st


async def test_agent_loads_the_start_point_once_saves_at_the_end_and_syncs_the_bucket(tmp_path):
    st = _store(tmp_path)
    clock = {"t": tz.parse("2027-03-22T21:20:00Z")}
    http = FakeHttp()

    async def up():
        return "UP"
    ag = agent_mod.Agent(st, http=http, link_state=up, sim_base="http://127.0.0.1:8080", sim_host="sim.c2o.live",
                         bucket="proj-control", clock=lambda: clock["t"])
    assert await ag.tick() == ["load w10-class"]
    load = [c for c in http.calls if c[1].endswith("/api/breakpoint/load")]
    assert load[0][2] == {"name": "card-LEOP-001"} and load[0][3]["Host"] == "sim.c2o.live"
    assert set(http.bucket) == {"timetable.json", "control.json"}
    assert st.controller_status()["wanted"] == {"ground": "on"}
    assert {b["name"] for b in st.get_json("sim_breakpoints.json")["breakpoints"]} == {"card-LEOP-001", "garnet-session"}
    # a restart of the welcome page in the middle of the session does not reload
    ag2 = agent_mod.Agent(st, http=http, link_state=up, sim_base="http://x", sim_host=None, bucket=None,
                          clock=lambda: tz.parse("2027-03-22T21:45:00Z"))
    assert await ag2.tick() == []
    clock["t"] = tz.parse("2027-03-23T00:32:00Z")
    assert await ag.tick() == ["save w10-class"]
    save = [c for c in http.calls if c[1].endswith("/api/breakpoint/save")]
    assert save[0][2] == {"name": f"{fixture.CLASS_ID}-w10-class-end"}
    http.bucket.clear()
    await ag.tick()
    assert http.bucket == {}                                     # unchanged files are not pushed again


async def test_agent_does_nothing_with_the_simulator_while_it_is_unlinked(tmp_path):
    st = _store(tmp_path)
    http = FakeHttp()

    async def down():
        return "DOWN"
    ag = agent_mod.Agent(st, http=http, link_state=down, sim_base="http://x", sim_host=None, bucket=None,
                         clock=lambda: tz.parse("2027-03-22T21:20:00Z"))
    assert await ag.tick() == [] and http.calls == []
