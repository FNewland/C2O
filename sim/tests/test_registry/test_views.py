"""The three signed-in views and the scheduling additions of December 2026: role-based access
(student, teaching assistant, owner), the private pick that never reaches a student, the hold
after a load, saved-state starts, simulator days until 23:00, clock-change weeks, the owner's
landing page, the instructor view's simulator actions, and the pages themselves. Invented people
only."""
from __future__ import annotations

import json
import logging
from pathlib import Path

import pytest
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

from c2o_registry import access, admin, agent as agent_mod, api, attention, controller, fixture, store as store_mod
from c2o_registry import timetable, tz, views

ROOT = Path(__file__).resolve().parents[3]
OWNER = "instructor.demo@c2o.live"
TA = fixture.TA
STUDENT = "ngozi.okafor@c2o.live"          # Garnet operator, FDIR and Propulsion
GREY = "aisha.rahman@c2o.live"             # Grey flight director
CLS = fixture.CLASS_ID
MARK = "ZQ-private-note-4471"              # a note no student answer may ever hold
CONTACT = "owner@example.org"


def hdr(user):
    return {"X-Goog-Authenticated-User-Email": f"accounts.google.com:{user}"} if user else {}


class FakeAgent:
    """What the instructor view drives: records the calls, answers like the simulator."""

    def __init__(self):
        self.calls = []

    async def load(self, name):
        self.calls.append(("load", name))
        return True, "loaded"

    async def sim_command(self, cmd):
        self.calls.append(("cmd", cmd))
        return True, "ok"


class Setup:
    def __init__(self, tmp: Path, now="2027-03-22T21:40:00Z"):
        self.clock = {"t": tz.parse(now)}
        st = store_mod.Store(tmp / "registry")
        doc = fixture.build_fixture(examples=False)
        st._write(f"classes/{CLS}.json", dict(doc["classes"][0], c2o_registry=1, kind="class", rev=1))
        slots = doc["timetable"]["slots"]
        for s in slots:
            if s["id"] == "w10-class":
                s["sim"]["scenario"] = "eps_undervoltage"       # the slot's own scenario: teaching team only
        st._write("timetable.json", {"c2o_registry": 1, "kind": "timetable", "rev": 1,
                                     "time_zone": doc["time_zone"], "slots": slots})
        self.store = st
        self.link = "UP"

        async def link_state():
            return self.link
        self.reg = api.Registry(st, domain="", link_state=link_state, clock=lambda: self.clock["t"],
                                env={"SMO_INSTRUCTORS": OWNER}, batch_key=b"k" * 48, csrf_secret=b"s" * 32,
                                schedule_path=ROOT / "design/docs/orbit_north/winter2027/schedule.yaml")
        self.agent = FakeAgent()
        self.reg.agent = self.agent
        from smo_common.web.http import setup_tool_app
        self.app = setup_tool_app(web.Application())
        api.register(self.app, self.reg)
        links = lambda r: {"design": "https://design.example/", "ops": "https://ops.example/",  # noqa: E731
                           "seats": "https://ops.example/seats", "crew": "https://sim.example/"}
        admin.register(self.app, contact=CONTACT, links=links)
        views.register(self.app, contact=CONTACT, links=links)

    def w(self, user):
        return {**hdr(user), "X-C2O-CSRF": self.reg.csrf_token(api.Ident(user, False, False, False))}


@pytest.fixture
async def s(tmp_path):
    st = Setup(tmp_path)
    c = TestClient(TestServer(st.app))
    await c.start_server()
    st.c = c
    yield st
    await c.close()


async def j(r, status=200):
    body = await r.text()
    assert r.status == status, body
    return json.loads(body) if body else None


# ── who may reach what ────────────────────────────────────────────────

TEACH_ROUTES = [
    ("GET", f"/api/registry/teach/{CLS}", None),
    ("GET", f"/api/registry/teach/{CLS}/picks/w10-class", None),
    ("PUT", f"/api/registry/teach/{CLS}/picks/w10-class", {"failures": ["eps_anomaly"]}),
    ("POST", f"/api/registry/teach/{CLS}/sim", {"action": "freeze"}),
    ("PUT", f"/api/registry/classes/{CLS}/settings", {"week": 3}),
    ("GET", f"/api/registry/classes/{CLS}/staged", None),
    ("PUT", f"/api/registry/classes/{CLS}/design-roles", {"customer": []}),
]
#: The owner's routes: accounts, class lists, classes, timetable edits, platform, teaching team.
OWNER_ROUTES = [
    ("GET", "/api/registry/admin/classes", None),
    ("POST", "/api/registry/admin/classes", {"id": "x-class", "title_en": "X"}),
    ("GET", f"/api/registry/admin/classes/{CLS}/people", None),
    ("POST", f"/api/registry/admin/classes/{CLS}/people", {"given": "A", "family": "B"}),
    ("PUT", f"/api/registry/admin/classes/{CLS}/people/zoe-nakamura", {"given": "Z"}),
    ("DELETE", f"/api/registry/admin/classes/{CLS}/people/zoe-nakamura", None),
    ("POST", f"/api/registry/admin/classes/{CLS}/batches", {}),
    ("GET", "/api/registry/admin/accounts", None),
    ("GET", "/api/registry/admin/platform", None),
    ("POST", "/api/registry/admin/platform/extend", {"minutes": 30}),
    ("GET", "/api/registry/admin/today", None),
    ("GET", "/api/registry/admin/audit", None),
    ("PUT", f"/api/registry/admin/classes/{CLS}/staff", {"staff": []}),
    ("PUT", "/api/registry/timetable", {"slots": []}),
    ("POST", "/api/registry/timetable/slots", {"id": "x"}),
    ("DELETE", "/api/registry/timetable/slots/w10-class", None),
    ("POST", "/api/registry/timetable/import", {}),
]


@pytest.mark.parametrize("method,path,body", TEACH_ROUTES + OWNER_ROUTES)
async def test_a_student_reaches_no_instructor_or_admin_route(s, method, path, body):
    kw = {"json": body} if body is not None else {}
    r = await s.c.request(method, path, headers=s.w(STUDENT), **kw)
    assert r.status == 403, (path, await r.text())


@pytest.mark.parametrize("method,path,body", OWNER_ROUTES)
async def test_a_teaching_assistant_reaches_no_account_or_owner_route(s, method, path, body):
    kw = {"json": body} if body is not None else {}
    r = await s.c.request(method, path, headers=s.w(TA), **kw)
    assert r.status == 403, (path, await r.text())


async def test_a_teaching_assistant_runs_the_session_of_their_class(s):
    t = await j(await s.c.get(f"/api/registry/teach/{CLS}", headers=hdr(TA)))
    assert t["role"] == "ta" and t["week"] == 10
    assert [x["id"] for x in t["now"]] == ["w10-class"] and t["now"][0]["sim"]["scenario"] == "eps_undervoltage"
    cls = await j(await s.c.get(f"/api/registry/classes/{CLS}", headers=hdr(TA)))
    p = cls["people"][0]
    assert "account_state" not in p and "contact" not in p and "twosv" not in p
    roles = cls["design"]["roles"]
    roles["customer"] = roles["customer"][:3]
    await j(await s.c.put(f"/api/registry/classes/{CLS}/design-roles", headers=s.w(TA), json={"roles": roles,
                                                                                           "preset": "9", "optional": ["propulsion_engineer"]}))
    await j(await s.c.put(f"/api/registry/classes/{CLS}/staged/week7", headers=s.w(TA), json={"design": {"customer": []}}))
    await j(await s.c.post(f"/api/registry/classes/{CLS}/staged/week7/apply", headers=s.w(TA), json={}))
    # the timetable they read holds drafts and the instructors' preparation of their class
    tt = await j(await s.c.get("/api/registry/timetable", headers=hdr(TA)))
    ids = {x["id"] for x in tt["slots"]}
    assert "prep-2027-02-28" in ids and "sim-2027-03-31-grey" in ids
    me = await j(await s.c.get("/api/registry/me", headers=hdr(TA)))
    assert me["teaching"] == [CLS] and me["classes"][0]["role"] == "ta" and not me["instructor"]


async def test_another_class_s_teaching_team_cannot_see_this_one(s):
    def fn(c):
        c["staff"] = []
    s.store.update_class(CLS, fn, by=OWNER, action="staff.set")
    r = await s.c.get(f"/api/registry/teach/{CLS}", headers=hdr(TA))
    assert r.status == 403
    r = await s.c.get(f"/api/registry/classes/{CLS}", headers=hdr(TA))
    assert r.status == 404


async def test_the_owner_sets_the_teaching_team_and_a_student_cannot_be_on_it(s):
    r = await s.c.put(f"/api/registry/admin/classes/{CLS}/staff", headers=s.w(OWNER),
                      json={"staff": [{"account": STUDENT, "given": "N", "family": "O", "role": "ta"}]})
    assert r.status == 400 and (await r.json())["error"] == "student"
    r = await s.c.put(f"/api/registry/admin/classes/{CLS}/staff", headers=s.w(OWNER),
                      json={"staff": [{"account": "kim.ta@elsewhere.org", "given": "K", "family": "T"}]})
    assert r.status == 400
    out = await j(await s.c.put(f"/api/registry/admin/classes/{CLS}/staff", headers=s.w(OWNER),
                                json={"staff": [{"account": "kim.ta", "given": "Kim", "family": "Tran", "role": "instructor"}]}))
    assert out["staff"] == [{"account": "kim.ta@c2o.live", "given": "Kim", "family": "Tran", "role": "instructor"}]
    assert (await s.c.get(f"/api/registry/teach/{CLS}", headers=hdr("kim.ta@c2o.live"))).status == 200
    assert (await s.c.get(f"/api/registry/teach/{CLS}", headers=hdr(TA))).status == 403


async def test_the_course_week_is_set_in_one_place(s):
    out = await j(await s.c.put(f"/api/registry/classes/{CLS}/settings", headers=s.w(TA), json={"week": 9}))
    assert out["week"] == 9
    out = await j(await s.c.put(f"/api/registry/classes/{CLS}/settings", headers=s.w(OWNER), json={"week": None}))
    assert out["week"] == 10                  # 22 March 2027 is week 10 once reading week is skipped
    r = await s.c.put(f"/api/registry/classes/{CLS}/settings", headers=s.w(OWNER), json={"week": 40})
    assert r.status == 400
    s.clock["t"] = tz.parse("2027-02-16T15:00:00Z")      # reading week counts with week 5
    out = await j(await s.c.put(f"/api/registry/classes/{CLS}/settings", headers=s.w(OWNER), json={}))
    assert out["week"] == 5


# ── the private pick ──────────────────────────────────────────────────

STUDENT_READS = ["/api/registry/me", "/api/registry/now", "/api/registry/timetable",
                 f"/api/registry/classes/{CLS}", f"/api/registry/classes/{CLS}/design-roles",
                 f"/api/registry/classes/{CLS}/ops", f"/api/registry/classes/{CLS}/teams", "/api/registry/catalog",
                 "/class"]


async def test_the_private_pick_never_reaches_a_student(s, caplog):
    caplog.set_level(logging.DEBUG)
    out = await j(await s.c.put(f"/api/registry/teach/{CLS}/picks/w10-class", headers=s.w(TA),
                                json={"failures": ["eps_undervoltage", "aocs_wheel_failure"], "note": MARK}))
    assert out["pick"]["failures"] == ["eps_undervoltage", "aocs_wheel_failure"]
    bad = await s.c.put(f"/api/registry/teach/{CLS}/picks/w10-class", headers=s.w(TA), json={"failures": ["no_such"]})
    assert bad.status == 400
    bad = await s.c.put(f"/api/registry/teach/{CLS}/picks/w01-class", headers=s.w(TA), json={"failures": []})
    assert bad.status == 404                                         # a class slot, not a simulator one
    # the teaching team reads it back
    t = await j(await s.c.get(f"/api/registry/teach/{CLS}", headers=hdr(TA)))
    assert next(x for x in t["sim_slots"] if x["id"] == "w10-class")["pick"]["note"] == MARK
    # before, during and after the slot, for an operator and an observer, nothing of it arrives
    for at in ("2027-03-22T21:00:00Z", "2027-03-22T21:40:00Z", "2027-03-23T00:35:00Z", "2027-03-15T21:40:00Z"):
        s.clock["t"] = tz.parse(at)
        for who in (STUDENT, GREY):
            for path in STUDENT_READS:
                r = await s.c.get(path, headers=hdr(who))
                text = await r.text()
                assert MARK not in text and '"pick"' not in text and '"failures"' not in text, (who, path)
                if path in ("/api/registry/now", "/api/registry/timetable"):
                    assert '"scenario"' not in text, (who, path)  # the slot's own scenario neither
            for path in (f"/api/registry/teach/{CLS}", f"/api/registry/teach/{CLS}/picks/w10-class"):
                assert (await s.c.get(path, headers=hdr(who))).status == 403
    # not in the timetable file (which the controller bucket receives), not in the audit, not in a log
    assert MARK not in (s.store.root / "timetable.json").read_text()
    assert "aocs_wheel_failure" not in (s.store.root / "timetable.json").read_text()
    audit = (s.store.root / "audit.jsonl").read_text()
    assert MARK not in audit and "aocs_wheel_failure" not in audit
    assert MARK not in caplog.text and "aocs_wheel_failure" not in caplog.text
    # mission control's slot view (smo_mcs.crew._slot_view calls timetable.view without staff)
    zone = tz.zone("America/Toronto")
    w10 = next(p for p in timetable.placed(s.store.timetable()["slots"], zone) if p.id == "w10-class")
    assert "scenario" not in timetable.view(w10)["sim"]
    assert timetable.view(w10, staff=True)["sim"]["scenario"] == "eps_undervoltage"
    # starting a scenario logs and audits the action, never its name
    caplog.clear()
    await j(await s.c.post(f"/api/registry/teach/{CLS}/sim", headers=s.w(TA),
                           json={"action": "scenario", "name": "aocs_wheel_failure"}))
    assert ("cmd", {"type": "start_scenario", "name": "aocs_wheel_failure"}) in s.agent.calls
    assert "aocs_wheel_failure" not in caplog.text
    assert "aocs_wheel_failure" not in (s.store.root / "audit.jsonl").read_text()


async def test_import_never_carries_a_pick_and_a_saved_start_comes_from_start_saved():
    doc = {"course": {"class_id": CLS, "timezone": "America/Toronto"}, "weeks": [{
        "week": 10, "class": {"date": "2027-03-22", "start": "2027-03-22T17:30:00-04:00"},
        "theme": {"en": "Simulation 1", "fr": "Simulation 1"},
        "platform": {"slots": [
            {"kind": "sim", "start": "2027-03-22T17:30:00-04:00", "end": "2027-03-22T20:30:00-04:00", "team": "garnet",
             "running": ["tools", "sim"], "sim": {"breakpoint": "crs-rout-01-day-start",
                                                 "failures_menu": ["eps_undervoltage"], "failures": ["obc_crash"]}},
            {"kind": "sim", "start": "2027-03-22T20:35:00-04:00", "end": "2027-03-22T21:45:00-04:00", "team": "grey",
             "running": ["tools", "sim"], "sim": {"breakpoint": "crs-rout-01-day-start"}},
            {"kind": "sim", "start": "2027-03-22T21:50:00-04:00", "end": "2027-03-22T23:00:00-04:00", "team": "garnet",
             "running": ["tools", "sim"], "sim": {"start_saved": "w10-class"}},
        ]}}]}
    slots = timetable.from_schedule(doc)
    text = json.dumps(slots)
    assert "failures" not in text and "obc_crash" not in text and "eps_undervoltage" not in text
    by = {x["id"]: x for x in slots}
    assert by["sim-2027-03-22-garnet"]["sim"]["start"] == {"type": "saved", "name": f"{CLS}-w10-class-end"}
    checked = {x["id"]: x for x in timetable.check_all(slots, tz.zone("America/Toronto"))}
    assert checked["w10-class"]["sim"]["hold"] is True                  # class session: held after the load
    assert checked["sim-2027-03-22-grey"]["sim"]["hold"] is False       # practice: runs on
    # the simulator day ends at 23:00 and the machines stop at 23:10, one window from 17:15
    ps = timetable.placed(list(checked.values()), tz.zone("America/Toronto"))
    w = controller.windows(ps, "sim")
    assert [(tz.utc_iso(a), tz.utc_iso(b)) for a, b in w] == [("2027-03-22T21:15:00Z", "2027-03-23T03:10:00Z")]


# ── the agent: hold, back-to-back slots, saved starts ────────────────

class FakeHttp:
    def __init__(self):
        self.calls = []

    async def request(self, method, url, *, headers=None, data=None, json_body=None):
        self.calls.append((method, url.split("8080")[-1], json_body))
        if url.endswith("/api/breakpoints"):
            return 200, b"[]"
        if url.endswith("/api/breakpoint/load"):
            return 200, (b'{"status": "failed", "error": "no such breakpoint"}' if json_body["name"] == "missing"
                         else b'{"status": "loaded"}')
        return 200, b'{"status": "ok"}'

    async def close(self):
        pass


def _day_store(tmp_path, first_start="crs-rout-01-day-start"):
    st = store_mod.Store(tmp_path / "reg")
    doc = fixture.build_fixture(examples=False)
    st._write(f"classes/{CLS}.json", dict(doc["classes"][0], c2o_registry=1, kind="class", rev=1))
    raw = [
        {"id": "w10-class", "date": "2027-03-22", "start": "17:30", "end": "20:30", "kind": "sim", "class": CLS,
         "sim": {"start": first_start, "on_console": "garnet", "observing": "grey"}},
        {"id": "p1", "date": "2027-03-22", "start": "20:35", "end": "21:45", "kind": "sim", "class": CLS,
         "team": "grey", "sim": {"start": "crs-rout-01-day-start", "on_console": "grey"}},
        {"id": "p2", "date": "2027-03-22", "start": "21:50", "end": "23:00", "kind": "sim", "class": CLS,
         "team": "garnet", "sim": {"start": {"type": "saved", "name": f"{CLS}-w10-class-end"}, "on_console": "garnet"}},
    ]
    zone = tz.zone("America/Toronto")
    st._write("timetable.json", {"c2o_registry": 1, "kind": "timetable", "rev": 1, "time_zone": "America/Toronto",
                                 "slots": timetable.check_all(raw, zone, classes=st.classes())})
    return st


async def test_the_agent_holds_class_sessions_and_never_reloads_in_the_middle_of_another_slot(tmp_path):
    st = _day_store(tmp_path)
    http = FakeHttp()
    clock = {"t": tz.parse("2027-03-22T21:16:00Z")}           # 17:16 Toronto (summer time)

    async def up():
        return "UP"
    ag = agent_mod.Agent(st, http=http, link_state=up, sim_base="http://127.0.0.1:8080", sim_host=None, bucket=None,
                         clock=lambda: clock["t"])
    assert await ag.tick() == ["load w10-class"]
    posts = [c for c in http.calls if c[0] == "POST"]
    assert posts == [("POST", "/api/breakpoint/load", {"name": "crs-rout-01-day-start"}),
                     ("POST", "/api/command", {"type": "freeze"})]
    assert ag.last_load("w10-class")["held"] is True
    # 20:21: practice 1 is within its lead time, but the class is still on: nothing happens
    http.calls.clear()
    clock["t"] = tz.parse("2027-03-23T00:21:00Z")
    assert await ag.tick() == []
    # 20:30: the class's end state is saved first, then practice 1 loads (and runs on: no hold)
    clock["t"] = tz.parse("2027-03-23T00:30:00Z")
    assert await ag.tick() == ["save w10-class", "load p1"]
    posts = [c[1:] for c in http.calls if c[0] == "POST"]
    assert posts == [("/api/breakpoint/save", {"name": f"{CLS}-w10-class-end"}),
                     ("/api/breakpoint/load", {"name": "crs-rout-01-day-start"})]
    # 21:46: practice 1 saved; practice 2 starts from the class's end state
    http.calls.clear()
    clock["t"] = tz.parse("2027-03-23T01:46:00Z")
    assert await ag.tick() == ["save p1", "load p2"]
    assert ("POST", "/api/breakpoint/load", {"name": f"{CLS}-w10-class-end"}) in http.calls


async def test_a_failed_load_is_recorded_and_shown_on_the_landing_page(tmp_path):
    st = _day_store(tmp_path, first_start="missing")
    http = FakeHttp()

    async def up():
        return "UP"
    at = tz.parse("2027-03-22T21:16:00Z")
    ag = agent_mod.Agent(st, http=http, link_state=up, sim_base="http://x:8080", sim_host=None, bucket=None,
                         clock=lambda: at)
    await ag.tick()
    rec = ag.last_load("w10-class")
    assert rec["ok"] is False and "no such" in rec["error"] and "held" not in rec
    d = attention.today(st.snapshot(), st, at=at, link_up=True)
    assert {"level": "warn", "code": "load-failed", "slot": "w10-class", "name": "missing"} in d["attention"]


# ── the instructor view drives the simulator ─────────────────────────

async def test_the_instructor_view_drives_the_simulator_in_its_slot_only(s):
    await j(await s.c.post(f"/api/registry/teach/{CLS}/sim", headers=s.w(TA), json={"action": "freeze"}))
    await j(await s.c.post(f"/api/registry/teach/{CLS}/sim", headers=s.w(TA), json={"action": "resume"}))
    await j(await s.c.post(f"/api/registry/teach/{CLS}/sim", headers=s.w(TA), json={"action": "load", "name": "card-LEOP-001"}))
    assert s.agent.calls == [("cmd", {"type": "freeze"}), ("cmd", {"type": "resume"}), ("load", "card-LEOP-001"),
                             ("cmd", {"type": "freeze"})]
    r = await s.c.post(f"/api/registry/teach/{CLS}/sim", headers=s.w(TA), json={"action": "load", "name": "../etc"})
    assert r.status == 400
    r = await s.c.post(f"/api/registry/teach/{CLS}/sim", headers=s.w(TA), json={"action": "scenario", "name": "rm -rf"})
    assert r.status == 400
    r = await s.c.post(f"/api/registry/teach/{CLS}/sim", headers=s.w(TA), json={"action": "shell"})
    assert r.status == 400
    s.link = "DOWN"
    r = await s.c.post(f"/api/registry/teach/{CLS}/sim", headers=s.w(TA), json={"action": "freeze"})
    assert r.status == 409 and (await r.json())["error"] == "no-link"
    s.link = "UP"
    s.clock["t"] = tz.parse("2027-03-24T15:00:00Z")                      # no slot: the TA may not
    r = await s.c.post(f"/api/registry/teach/{CLS}/sim", headers=s.w(TA), json={"action": "freeze"})
    assert r.status == 409 and (await r.json())["error"] == "not-in-slot"
    await j(await s.c.post(f"/api/registry/teach/{CLS}/sim", headers=s.w(OWNER), json={"action": "freeze"}))
    # without CSRF nothing happens
    r = await s.c.post(f"/api/registry/teach/{CLS}/sim", headers=hdr(OWNER), json={"action": "freeze"})
    assert r.status == 403


async def test_a_teaching_assistant_watches_mission_control_without_a_console_position(s):
    now = await j(await s.c.get("/api/registry/now", headers=hdr(TA)))
    assert now["sim"]["as"] == "viewer" and now["sim"]["may_view"] and not now["sim"]["may_command"]
    assert now["slot"]["sim"]["scenario"] == "eps_undervoltage"


# ── clock changes and the landing page ───────────────────────────────

def test_clock_change_weeks_keep_toronto_clock_time():
    zone = tz.zone("America/Toronto")
    before = timetable.place({"id": "a", "date": "2027-03-08", "start": "17:30", "end": "20:30"}, zone)
    after = timetable.place({"id": "b", "date": "2027-03-15", "start": "17:30", "end": "20:30"}, zone)
    assert tz.iso(before.start).endswith("-05:00") and tz.iso(after.start).endswith("-04:00")
    assert tz.utc_iso(before.start) == "2027-03-08T22:30:00Z" and tz.utc_iso(after.start) == "2027-03-15T21:30:00Z"
    assert attention.clock_changes(zone, tz.parse("2027-03-08T15:00:00Z")) == ["2027-03-14"]
    assert attention.clock_changes(zone, tz.parse("2027-10-25T15:00:00Z")) == ["2027-11-07"]


async def test_the_owner_s_landing_page_lists_what_needs_attention(s):
    s.clock["t"] = tz.parse("2027-03-10T15:00:00Z")
    d = await j(await s.c.get("/api/registry/admin/today", headers=hdr(OWNER)))
    codes = {a["code"] for a in d["attention"]}
    assert {"clock-change", "no-pick", "controller-silent", "batch-waiting", "no-2sv"} <= codes
    assert any(a["code"] == "no-pick" and a["slot"] == "w10-class" for a in d["attention"])
    assert d["classes"][0]["week"] == 8 and d["classes"][0]["staff"] == 1
    await j(await s.c.put(f"/api/registry/teach/{CLS}/picks/w10-class", headers=s.w(OWNER),
                          json={"failures": ["eps_undervoltage"]}))
    d = await j(await s.c.get("/api/registry/admin/today", headers=hdr(OWNER)))
    assert not any(a["code"] == "no-pick" and a["slot"] == "w10-class" for a in d["attention"])
    assert MARK not in json.dumps(d)
    s.clock["t"] = tz.parse("2027-03-20T15:00:00Z")              # the draft practice of 31 March is near
    d = await j(await s.c.get("/api/registry/admin/today", headers=hdr(OWNER)))
    assert any(a["code"] == "drafts" and a["first"] == "2027-03-31" for a in d["attention"])


def test_course_start_points_are_offered_before_the_simulator_lists_them(tmp_path):
    from c2o_registry import catalog
    bps = catalog.known_breakpoints(tmp_path)
    course = [b for b in bps if b["kind"] == "course"]
    assert course and all(b["name"].startswith("crs-") for b in course)
    assert {b["built"] for b in course} == {None}                  # never read from the simulator
    (tmp_path / "sim_breakpoints.json").write_text(json.dumps({"breakpoints": [{"name": course[0]["name"]}]}))
    bps = {b["name"]: b for b in catalog.known_breakpoints(tmp_path)}
    assert bps[course[0]["name"]]["built"] is True and bps[course[1]["name"]]["built"] is False


# ── the pages ─────────────────────────────────────────────────────────

async def test_each_view_opens_for_its_people_only(s):
    for path, who, status in (("/teach", TA, 200), ("/teach", OWNER, 200), ("/teach", STUDENT, 403),
                              ("/class", STUDENT, 200), ("/class", TA, 200), ("/class?lang=fr", STUDENT, 200),
                              ("/admin/today", OWNER, 200), ("/admin/today", TA, 403), ("/admin/today", STUDENT, 403),
                              ("/admin/timetable?lang=fr", OWNER, 200)):
        r = await s.c.get(path, headers=hdr(who))
        assert r.status == status, (path, who)
        text = await r.text()
        if status == 200:
            assert '<html lang="' in text and "<h2" in text and 'class="ds-skip"' in text
        if path.endswith("lang=fr") and status == 200:
            assert 'lang="fr"' in text
    r = await s.c.get("/class", headers=hdr(STUDENT))
    boot = (await r.text()).split('<script id="ad-boot" type="application/json">')[1].split("</script>")[0]
    links = json.loads(boot)["links"]
    assert "crew" not in links and "seats" not in links and links["design"].startswith("https://")
    for js in ("/teach/teach.js", "/class/class.js", "/class/panel.js", "/admin/admin.js"):
        assert (await s.c.get(js)).status == 200
    fr = await j(await s.c.get("/class/panel-strings"))
    assert fr["fr"]["Your class"] == "Votre classe"
    assert (await s.c.get("/admin", allow_redirects=False)).headers["Location"].startswith("/admin/today")


def test_every_string_of_the_new_views_has_its_french():
    import re
    from c2o_registry import admin_strings
    here = Path(admin.__file__).parent
    keys = set()
    for f in ("admin.js", "teach.js", "class.js", "panel.js"):
        keys |= {k.replace('\\"', '"') for k in re.findall(r'\bT\(\s*"((?:[^"\\]|\\.)*)"', (here / f).read_text())}
    keys = {k for k in keys if re.search(r"[A-Za-z]{3}", k)}
    missing = sorted(k for k in keys if k not in admin_strings.FR)
    assert not missing, missing
    assert "journal de bord" in admin_strings.FR["The platform stops at {{t}}. Download your logbook before then."]
