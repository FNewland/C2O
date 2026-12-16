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


def test_a_failed_or_damaged_read_never_stops_a_running_vm():
    """A storage error on one file used to empty the timetable and every override, so the run
    stopped everything that was on (found 2026-12-16)."""
    class Flaky(FakeGoogle):
        bad, junk = "", None

        def read(self, bucket, name):
            if name == self.bad:
                if self.junk is not None:
                    return self.junk
                raise RuntimeError(f"read gs://{bucket}/{name}: HTTP 503")
            return super().read(bucket, name)

    vms = {"c2o-ground-vm": "RUNNING", "c2o-sim-vm": "TERMINATED", "c2o-voice-vm": "RUNNING"}
    files = {("ctl", "timetable.json"): TT, ("ctl", "override.json"): {"up": {"until": "2027-06-01T20:00:00Z"}}}
    now = tz.parse("2027-06-01T18:00:00Z")                     # no slot; kept on by `c2o up`
    for bad in ("timetable.json", "control.json", "override.json", "status.json"):
        for junk in (None, [1, 2]):
            g = Flaky(vms, files)
            g.bad, g.junk = bad, junk
            st = main.run_once(g, now, cfg())
            assert not [c for c in g.calls if c[1] == "stop"], (bad, junk, g.calls)
            if junk is None:
                assert any(w["code"] == "bucket-unreadable" and bad in w["detail"] for w in st["warnings"])
    # the override really has run out and everything reads: the stop goes ahead
    g = Flaky(vms, files)
    main.run_once(g, tz.parse("2027-06-01T20:05:00Z"), cfg())
    assert sorted(g.calls) == [("c2o-ground-vm", "stop"), ("c2o-voice-vm", "stop")]
    # a timetable that cannot be placed holds stops too, and says so
    g = FakeGoogle(vms, {("ctl", "timetable.json"): {"slots": [{"bad": 1}]}})
    st = main.run_once(g, now, cfg())
    assert g.calls == [] and {"bad-timetable", "stop-held"} <= {w["code"] for w in st["warnings"]}
    # a slot still starts its machines when only the status file is unreadable
    g = Flaky({k: "TERMINATED" for k in vms}, {("ctl", "timetable.json"): TT})
    g.bad = "status.json"
    main.run_once(g, tz.parse("2027-03-22T21:20:00Z"), cfg())
    assert ("c2o-ground-vm", "start") in g.calls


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


# ── the wake page (/wake behind the load balancer's sign-in) ──────────
import base64  # noqa: E402
import time  # noqa: E402

import pytest  # noqa: E402

AUD = "/projects/1/global/backendServices/2"
OWNER = "owner@c2o.live"


class Req:
    def __init__(self, method="GET", path="/wake", headers=None, form=None, args=None):
        self.method, self.path, self.headers, self.form, self.args = method, path, headers or {}, form or {}, args or {}


def _b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


@pytest.fixture(scope="module")
def signer():
    pytest.importorskip("cryptography")
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature

    key = ec.generate_private_key(ec.SECP256R1())
    n = key.public_key().public_numbers()
    keys = {"k1": {"kid": "k1", "kty": "EC", "crv": "P-256", "alg": "ES256",
                   "x": _b64u(n.x.to_bytes(32, "big")), "y": _b64u(n.y.to_bytes(32, "big"))}}

    def sign(email=OWNER, aud=AUD, iss=main.IAP_ISSUER, exp_in=600, kid="k1", with_key=key):
        now = int(time.time())
        head = _b64u(json.dumps({"alg": "ES256", "typ": "JWT", "kid": kid}).encode())
        body = _b64u(json.dumps({"aud": aud, "iss": iss, "email": email, "iat": now, "exp": now + exp_in}).encode())
        r, s = decode_dss_signature(with_key.sign(f"{head}.{body}".encode(), ec.ECDSA(hashes.SHA256())))
        return f"{head}.{body}." + _b64u(r.to_bytes(32, "big") + s.to_bytes(32, "big"))

    sign.other_key = ec.generate_private_key(ec.SECP256R1())
    return keys, sign


def wcfg():
    c = cfg()
    c.update(wake_users=[OWNER], wake_audience=AUD, wake_origin="https://app.c2o.live")
    return c


def _google():
    return FakeGoogle({"c2o-ground-vm": "TERMINATED", "c2o-sim-vm": "TERMINATED", "c2o-voice-vm": "TERMINATED"},
                      {("ctl", "timetable.json"): TT})


NIGHT = tz.parse("2027-01-06T03:00:00Z")          # nothing timetabled


def test_wake_page_is_off_unless_configured_and_the_asleep_page_then_has_no_link(signer):
    keys, sign = signer
    g = _google()
    r = main.wake(Req(headers={"X-Goog-IAP-JWT-Assertion": sign()}), cfg(), g, NIGHT, keys)
    assert r[1] == 404
    main.run_once(g, NIGHT, cfg())
    assert "/wake" not in g.writes[("site", "asleep/index.html")].decode()
    g2 = _google()
    main.run_once(g2, NIGHT, wcfg())
    page = g2.writes[("site", "asleep/index.html")].decode()
    assert 'href="https://app.c2o.live/wake"' in page and "Équipe du cours" in page


def test_wake_page_refuses_everything_but_a_named_account_with_a_good_signed_header(signer):
    keys, sign = signer
    g = _google()
    bad = [{}, {"X-Goog-IAP-JWT-Assertion": "a.b.c"},
           {"X-Goog-Authenticated-User-Email": "accounts.google.com:" + OWNER},      # the plain header is not proof
           {"X-Goog-IAP-JWT-Assertion": sign(aud="/projects/1/global/backendServices/9")},
           {"X-Goog-IAP-JWT-Assertion": sign(iss="https://example.org")},
           {"X-Goog-IAP-JWT-Assertion": sign(exp_in=-3600)},
           {"X-Goog-IAP-JWT-Assertion": sign(with_key=sign.other_key)},
           {"X-Goog-IAP-JWT-Assertion": sign(kid="k2")},
           {"X-Goog-IAP-JWT-Assertion": sign(email="student@c2o.live")}]
    for h in bad:
        for method in ("GET", "POST"):
            r = main.wake(Req(method, headers={**h, "Origin": "https://app.c2o.live"}, form={"do": "up", "hours": "3"}),
                          wcfg(), g, NIGHT, keys)
            assert r[1] == 403, h
    assert g.calls == [] and ("ctl", "override.json") not in g.files


def test_wake_post_needs_the_pages_own_origin_and_a_known_duration(signer):
    keys, sign = signer
    g = _google()
    h = {"X-Goog-IAP-JWT-Assertion": sign()}
    assert main.wake(Req("POST", headers=h, form={"do": "up", "hours": "3"}), wcfg(), g, NIGHT, keys)[1] == 403
    assert main.wake(Req("POST", headers={**h, "Origin": "https://evil.example"}, form={"do": "up", "hours": "3"}),
                     wcfg(), g, NIGHT, keys)[1] == 403
    assert main.wake(Req("POST", headers={**h, "Origin": "https://app.c2o.live"}, form={"do": "up", "hours": "48"}),
                     wcfg(), g, NIGHT, keys)[1] == 400
    assert g.calls == [] and ("ctl", "override.json") not in g.files


def test_wake_starts_ground_and_voice_at_once_and_the_simulator_only_when_asked(signer):
    keys, sign = signer
    h = {"X-Goog-IAP-JWT-Assertion": sign(), "Origin": "https://app.c2o.live"}
    g = _google()
    g.files[("ctl", "override.json")] = {"paused": False, "down": {"until": "2027-01-06T04:00:00Z"}}
    r = main.wake(Req("POST", headers=h, form={"do": "up", "hours": "1"}), wcfg(), g, NIGHT, keys)
    assert r[1] == 303 and r[2]["Location"] == "/wake?done=up"
    assert sorted(g.calls) == [("c2o-ground-vm", "start"), ("c2o-voice-vm", "start")]
    ovr = g.files[("ctl", "override.json")]
    assert ovr["up"] == {"until": "2027-01-06T04:00:00Z", "sim": False, "by": "wake-page:" + OWNER} and "down" not in ovr
    page = main.wake(Req(headers=h, args={"done": "up"}), wcfg(), g, NIGHT, keys)
    assert page[1] == 200 and "Kept awake until" in page[0] and "23:00 on Tuesday 5 January" in page[0]
    assert "Signed in as " + OWNER in page[0] and page[2]["Cache-Control"] == "no-store"
    # the same decision as `c2o up --for 1h`: an hour later the controller stops them again
    g.calls.clear()
    main.run_once(g, tz.parse("2027-01-06T04:05:00Z"), wcfg())
    assert sorted(g.calls) == [("c2o-ground-vm", "stop"), ("c2o-voice-vm", "stop")]

    g = _google()
    main.wake(Req("POST", headers=h, form={"do": "up", "hours": "3", "sim": "1"}), wcfg(), g, NIGHT, keys)
    assert ("c2o-sim-vm", "start") in g.calls and g.files[("ctl", "override.json")]["up"]["sim"] is True
    g.calls.clear()
    r = main.wake(Req("POST", headers=h, form={"do": "release"}), wcfg(), g, NIGHT, keys)
    assert r[2]["Location"] == "/wake?done=release" and "up" not in g.files[("ctl", "override.json")]
    assert sorted(g.calls) == [("c2o-ground-vm", "stop"), ("c2o-sim-vm", "stop"), ("c2o-voice-vm", "stop")]


def test_the_scheduler_call_is_untouched_and_wake_paths_never_reach_it(monkeypatch):
    seen = []
    monkeypatch.setattr(main, "run_once", lambda io, now, c, **k: seen.append("tick") or
                        {"at": "", "wanted": {}, "actual": {}, "done": [], "warnings": [], "reason": ""})
    assert main.tick(Req("POST", path="/"))[1] == 200 and seen == ["tick"]
    assert main.tick(Req("GET", path="/wake"))[1] == 404 and main.tick(Req("POST", path="/wake/x"))[1] == 404
    assert seen == ["tick"]
