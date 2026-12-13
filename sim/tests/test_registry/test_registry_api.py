"""The registry API on the welcome page: identity, instructor-only routes refusing students,
CSRF, the role and team editors, prepared sets, the timetable, class-list import, batches, the
fixture mode and the cloud's signed-header rule. Invented people only."""
from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

import pytest
from aiohttp import FormData, web
from aiohttp.test_utils import TestClient, TestServer

from c2o_registry import access, admin, api, batches, fixture, store as store_mod, tz

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "deploy" / "gcp"))
import registry_cli  # noqa: E402

PROF = "instructor.demo@c2o.live"
KEY = b"k" * 48
CLS = fixture.CLASS_ID


def hdr(user: str | None) -> dict:
    return {"X-Goog-Authenticated-User-Email": f"accounts.google.com:{user}"} if user else {}


class Setup:
    def __init__(self, tmp: Path, *, now="2027-03-22T21:40:00Z", seed=True, domain="", fixture_mode=False):
        self.env = {"SMO_INSTRUCTORS": PROF}
        if fixture_mode:
            st = store_mod.Store.from_fixture(ROOT / "shared" / "registry_fixture.json")
        else:
            st = store_mod.Store(tmp / "registry")
            if seed:
                doc = fixture.build_fixture(examples=False)
                cls = dict(doc["classes"][0], c2o_registry=1, kind="class", rev=1)
                st._write(f"classes/{CLS}.json", cls)
                st._write("timetable.json", {"c2o_registry": 1, "kind": "timetable", "rev": 1,
                                             "time_zone": doc["time_zone"], "slots": doc["timetable"]["slots"]})
        self.store = st
        self.link = "UP"

        async def link_state():
            return self.link
        self.reg = api.Registry(st, domain=domain, link_state=link_state, clock=lambda: tz.parse(now),
                                env=self.env, batch_key=KEY, csrf_secret=b"s" * 32,
                                schedule_path=ROOT / "design/docs/orbit_north/winter2027/schedule.yaml")
        from smo_common.web.http import setup_tool_app
        self.app = setup_tool_app(web.Application())
        api.register(self.app, self.reg)
        admin.register(self.app, contact="franz.newland@gmail.com")

    def csrf(self, user):
        return self.reg.csrf_token(api.Ident(user, False, False, False))

    def w(self, user):            # write headers
        return {**hdr(user), "X-C2O-CSRF": self.csrf(user)}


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


# ── identity and what each person sees ────────────────────────────────

async def test_me_for_a_student_an_instructor_and_a_stranger(s):
    me = await j(await s.c.get("/api/registry/me", headers=hdr("ngozi.okafor@c2o.live")))
    assert me["person"]["id"] == "ngozi-okafor" and me["classes"][0]["team"] == "garnet"
    assert {x["position"] for x in me["classes"][0]["ops"]["operator"]} == {"fdir_systems", "propulsion"}
    assert set(me["classes"][0]["design"]["roles"]) == {"systems_engineer", "customer"}
    prof = await j(await s.c.get("/api/registry/me", headers=hdr(PROF)))
    assert prof["instructor"] and prof["classes"][0]["role"] == "instructor"
    other = await j(await s.c.get("/api/registry/me", headers=hdr("someone@c2o.live")))
    assert other["classes"] == [] and other["person"] is None


async def test_member_sees_names_only_and_a_stranger_sees_nothing(s):
    m = await j(await s.c.get(f"/api/registry/classes/{CLS}", headers=hdr("zoe.nakamura@c2o.live")))
    assert set(m["people"][0]) == {"id", "given", "family"}
    assert "example.org" not in json.dumps(m) and "@c2o.live" not in json.dumps(m)
    assert (await s.c.get(f"/api/registry/classes/{CLS}", headers=hdr("someone@c2o.live"))).status == 404
    i = await j(await s.c.get(f"/api/registry/classes/{CLS}", headers=hdr(PROF)))
    assert "account" in i["people"][0] and "contact" not in i["people"][0]
    people = await j(await s.c.get(f"/api/registry/admin/classes/{CLS}/people", headers=hdr(PROF)))
    assert people["people"][0]["contact"].endswith("@example.org")


INSTRUCTOR_ROUTES = [
    ("PUT", f"/api/registry/classes/{CLS}/design-roles"), ("PUT", f"/api/registry/classes/{CLS}/ops"),
    ("PUT", f"/api/registry/classes/{CLS}/teams"), ("PUT", f"/api/registry/classes/{CLS}/missions"),
    ("GET", f"/api/registry/classes/{CLS}/staged"), ("PUT", f"/api/registry/classes/{CLS}/staged/x"),
    ("POST", f"/api/registry/classes/{CLS}/staged/x/apply"), ("PUT", "/api/registry/timetable"),
    ("POST", "/api/registry/timetable/slots"), ("PUT", "/api/registry/timetable/slots/w01-class"),
    ("DELETE", "/api/registry/timetable/slots/w01-class"), ("POST", "/api/registry/timetable/copy"),
    ("POST", "/api/registry/timetable/import"), ("GET", "/api/registry/admin/classes"),
    ("POST", "/api/registry/admin/classes"), ("GET", f"/api/registry/admin/classes/{CLS}/people"),
    ("POST", f"/api/registry/admin/classes/{CLS}/people"), ("DELETE", f"/api/registry/admin/classes/{CLS}/people/zoe-nakamura"),
    ("POST", f"/api/registry/admin/classes/{CLS}/import"), ("POST", f"/api/registry/admin/classes/{CLS}/batches"),
    ("GET", "/api/registry/admin/accounts"), ("GET", "/api/registry/admin/platform"),
    ("POST", "/api/registry/admin/platform/extend"), ("POST", "/api/registry/admin/platform/session"),
    ("GET", "/api/registry/admin/audit"), ("PUT", f"/api/registry/admin/classes/{CLS}/state"),
]


@pytest.mark.parametrize("method,path", INSTRUCTOR_ROUTES)
async def test_instructor_routes_refuse_students(s, method, path):
    r = await s.c.request(method, path, headers=s.w("zoe.nakamura@c2o.live"), json={})
    assert r.status in (403, 404), (method, path, r.status)
    assert (await r.json())["error"] in ("instructors-only", "not-found")
    before = (ROOT / "x").exists()        # nothing to do; the store must be unchanged:
    assert s.store.audit_tail() == [] and not before


async def test_admin_pages_refuse_students_and_serve_instructors_in_both_languages(s):
    r = await s.c.get("/admin/roles", headers=hdr("zoe.nakamura@c2o.live"))
    assert r.status == 403 and "franz.newland@gmail.com" in await r.text()
    for lang, word in (("en", "Timetable"), ("fr", "Planning")):
        r = await s.c.get(f"/admin/timetable?lang={lang}", headers=hdr(PROF))
        t = await r.text()
        assert r.status == 200 and word in t and 'data-server-lang="%s"' % lang in t
        assert 'aria-current="page"' in t and 'role="status"' in t
    assert (await s.c.get("/admin/admin.js", headers=hdr(PROF))).status == 200
    assert (await s.c.get("/admin", headers=hdr(PROF), allow_redirects=False)).status == 302


async def test_writes_need_the_csrf_token_and_the_own_origin(tmp_path):
    st = Setup(tmp_path, domain="")
    c = TestClient(TestServer(st.app)); await c.start_server()
    try:
        body = {"customer": []}
        r = await c.put(f"/api/registry/classes/{CLS}/design-roles", headers=hdr(PROF), json=body)
        assert r.status == 403 and (await r.json())["error"] == "csrf"
        r = await c.put(f"/api/registry/classes/{CLS}/design-roles", headers={**st.w(PROF), "Content-Type": "text/plain"},
                        data=json.dumps(body))
        assert r.status == 415
    finally:
        await c.close()


async def test_cloud_without_verified_sign_in_refuses_changes(tmp_path):
    st = Setup(tmp_path, domain="c2o.live")
    c = TestClient(TestServer(st.app)); await c.start_server()
    try:
        r = await c.put(f"/api/registry/classes/{CLS}/design-roles", headers=st.w(PROF), json={})
        assert r.status == 403 and (await r.json())["error"] == "audience-unset"
        assert (await c.get("/api/registry/me", headers=hdr(PROF))).status == 200
        # with an audience configured, a request without IAP's signed header is refused outright
        class V:
            audiences = frozenset({"/projects/1/global/backendServices/2"})
            async def verify(self, token):
                from smo_common.web.iap_jwt import IapJwtError
                raise IapJwtError("missing", "no")
        st.reg.verifier = V()
        r = await c.get("/api/registry/me", headers=hdr(PROF))
        assert r.status == 403 and (await r.json())["error"] == "sign-in-unverified"
        # and a verified one is accepted, the plain header must agree
        class OK(V):
            async def verify(self, token):
                return {"email": PROF}
        st.reg.verifier = OK()
        r = await c.put(f"/api/registry/classes/{CLS}/teams", headers={**st.w(PROF), "X-Goog-IAP-JWT-Assertion": "t",
                                                                       "Origin": "https://app.c2o.live"}, json={})
        assert r.status == 200, await r.text()
        r = await c.put(f"/api/registry/classes/{CLS}/teams", headers={**st.w(PROF), "X-Goog-IAP-JWT-Assertion": "t",
                                                                       "Origin": "https://evil.example"}, json={})
        assert r.status == 403 and (await r.json())["error"] == "origin"
    finally:
        await c.close()


# ── role and team editors ──────────────────────────────────────────────

async def test_design_roles_many_per_role_everyone_and_revisions(s):
    cur = await s.c.get(f"/api/registry/classes/{CLS}/design-roles", headers=hdr(PROF))
    rev = cur.headers["ETag"]
    roles = await cur.json()
    everyone = roles["customer"]
    roles["mission_analyst"] = everyone                              # everyone in one role
    roles["team_leader"] = ["zoe-nakamura", "zoe-nakamura", "wei-zhang"]
    r = await s.c.put(f"/api/registry/classes/{CLS}/design-roles", headers={**s.w(PROF), "If-Match": rev}, json=roles)
    out = await j(r)
    assert out["team_leader"] == ["zoe-nakamura", "wei-zhang"] and len(out["mission_analyst"]) == 26
    r = await s.c.put(f"/api/registry/classes/{CLS}/design-roles", headers={**s.w(PROF), "If-Match": rev}, json=roles)
    assert r.status == 409 and (await r.json())["error"] == "stale"
    bad = await s.c.put(f"/api/registry/classes/{CLS}/design-roles", headers=s.w(PROF), json={"customer": ["nobody"]})
    assert bad.status == 400 and (await bad.json())["error"] == "unknown-person"
    bad = await s.c.put(f"/api/registry/classes/{CLS}/design-roles", headers=s.w(PROF), json={"wizard": []})
    assert bad.status == 400
    four = await j(await s.c.put(f"/api/registry/classes/{CLS}/design-roles", headers=s.w(PROF),
                                 json={"preset": "4", "optional": [], "roles": {"team_leader+systems_engineer": ["wei-zhang"]}}))
    assert set(four) == {"team_leader+systems_engineer", "mission_analyst+payload_lead", "power_engineer+thermal_engineer",
                         "aocs_engineer+comms_engineer+structures_engineer", "customer", "observer"}
    me = await j(await s.c.get("/api/registry/me", headers=hdr("wei.zhang@c2o.live")))
    assert me["classes"][0]["design"]["roles"] == ["team_leader+systems_engineer"]
    assert any(a["action"] == "design.set" and a["by"] == PROF for a in s.store.audit_tail())


async def test_ops_operators_join_their_team_and_conflicts_are_refused(s):
    ops = await j(await s.c.get(f"/api/registry/classes/{CLS}/ops", headers=hdr(PROF)))
    # a grey member made a garnet operator: refused (one team per person)
    ops["garnet"]["aocs"]["operators"].append("sofia-rossi")
    r = await s.c.put(f"/api/registry/classes/{CLS}/ops", headers=s.w(PROF), json=ops)
    assert r.status == 400 and (await r.json())["error"] == "two-teams"
    # someone without a team becomes an operator of two positions and joins garnet
    await j(await s.c.put(f"/api/registry/classes/{CLS}/teams", headers=s.w(PROF),
                          json={"grey": [x for x in (await j(await s.c.get(f"/api/registry/classes/{CLS}/teams", headers=hdr(PROF))))["grey"] if x != "sofia-rossi"]}))
    ops = await j(await s.c.get(f"/api/registry/classes/{CLS}/ops", headers=hdr(PROF)))
    for p in ("ttc", "aocs"):
        ops["grey"][p]["operators"] = [x for x in ops["grey"][p]["operators"] if x != "sofia-rossi"]
        ops["garnet"][p]["operators"].append("sofia-rossi")
    ops["grey"]["propulsion"]["operators"] = [x for x in ops["grey"]["propulsion"]["operators"] if x != "sofia-rossi"]
    await j(await s.c.put(f"/api/registry/classes/{CLS}/ops", headers=s.w(PROF), json=ops))
    teams = await j(await s.c.get(f"/api/registry/classes/{CLS}/teams", headers=hdr(PROF)))
    assert "sofia-rossi" in teams["garnet"]
    ops["garnet"]["ttc"]["observers"].append("sofia-rossi")
    r = await s.c.put(f"/api/registry/classes/{CLS}/ops", headers=s.w(PROF), json=ops)
    assert (await r.json())["error"] == "operator-observer"


async def test_prepared_sets_are_checked_kept_and_applied_in_one_action(s):
    roles = await j(await s.c.get(f"/api/registry/classes/{CLS}/design-roles", headers=hdr(PROF)))
    everyone = roles["customer"]
    week2 = {"title": "Week 2 subteams", "design": {"preset": "9", "optional": ["propulsion_engineer", "cost_engineer"],
                                                    "roles": {"payload_lead": everyone[:4], "customer": everyone}}}
    await j(await s.c.put(f"/api/registry/classes/{CLS}/staged/week2-subteams", headers=s.w(PROF), json=week2))
    bad = await s.c.put(f"/api/registry/classes/{CLS}/staged/bad", headers=s.w(PROF),
                        json={"design": {"roles": {"customer": ["nobody"]}}})
    assert bad.status == 400
    sets = await j(await s.c.get(f"/api/registry/classes/{CLS}/staged", headers=hdr(PROF)))
    assert list(sets) == ["week2-subteams"]
    before = await j(await s.c.get(f"/api/registry/classes/{CLS}/design-roles", headers=hdr(PROF)))
    assert "cost_engineer" not in before
    await j(await s.c.post(f"/api/registry/classes/{CLS}/staged/week2-subteams/apply", headers=s.w(PROF), json={}))
    after = await j(await s.c.get(f"/api/registry/classes/{CLS}/design-roles", headers=hdr(PROF)))
    assert after["payload_lead"] == everyone[:4] and after["team_leader"] == [] and "cost_engineer" in after
    student = await s.c.get(f"/api/registry/classes/{CLS}", headers=hdr("zoe.nakamura@c2o.live"))
    assert "staged" not in await student.json()


# ── timetable and now ──────────────────────────────────────────────────

async def test_now_gates_the_simulator_by_slot(s):
    garnet = await j(await s.c.get("/api/registry/now", headers=hdr("ngozi.okafor@c2o.live")))
    assert garnet["slot"]["id"] == "w10-class" and garnet["sim"]["as"] == "operator" and garnet["sim"]["may_command"]
    grey = await j(await s.c.get("/api/registry/now", headers=hdr("aisha.rahman@c2o.live")))
    assert grey["sim"]["as"] == "observer" and not grey["sim"]["may_command"]
    assert garnet["open"] == {"design": True, "tools": True, "sim": True}
    assert garnet["stopping"]["at"] == "2027-03-23T00:40:00Z"


async def test_console_plan_by_position_prepares_a_mixed_crew(s):
    """Week 9's mixed crew prepared in the timetable: sim.console {position: team}. /now reports, per
    position, operator where the person's team flies it and observer where the other team does."""
    tt = await j(await s.c.get("/api/registry/timetable", headers=hdr(PROF)))
    w10 = next(x for x in tt["slots"] if x["id"] == "w10-class")
    keep = {k: w10[k] for k in ("id", "date", "start", "end", "kind", "class", "audience", "title", "runs", "sim")}
    bad = {**keep, "sim": {**w10["sim"], "console": {"captain": "grey"}}}
    r = await s.c.put("/api/registry/timetable/slots/w10-class", headers=s.w(PROF), json=bad)
    assert r.status == 400 and "captain" in (await r.json())["message"]
    plan = {**keep, "sim": {**w10["sim"], "console": {"fdir_systems": "grey", "aocs": ""}}}
    await j(await s.c.put("/api/registry/timetable/slots/w10-class", headers=s.w(PROF), json=plan))
    stored = next(x for x in (await j(await s.c.get("/api/registry/timetable", headers=hdr(PROF))))["slots"] if x["id"] == "w10-class")
    assert stored["sim"]["console"] == {"fdir_systems": "grey"}
    # Ngozi operates FDIR and Propulsion for Garnet: Propulsion stays Garnet's, FDIR is now Grey's
    ng = (await j(await s.c.get("/api/registry/now", headers=hdr("ngozi.okafor@c2o.live"))))["sim"]
    assert ng["as"] == "operator" and ng["positions"] == [{"team": "garnet", "position": "propulsion"}]
    assert {"team": "grey", "position": "fdir_systems", "role": "observer", "own": "garnet"} in ng["seats"]
    # Sam Lee operates FDIR for Grey: an operator tonight although Grey is the observing team
    sam = (await j(await s.c.get("/api/registry/now", headers=hdr("sam.lee2@c2o.live"))))["sim"]
    assert sam["as"] == "operator" and sam["may_command"]
    assert {"team": "grey", "position": "fdir_systems"} in sam["positions"]


async def test_students_never_see_drafts_or_instructor_preparation(s):
    stu = await j(await s.c.get("/api/registry/timetable", headers=hdr("lea-fortin@c2o.live".replace("-", "."))))
    ids = {x["id"] for x in stu["slots"]}
    assert "prep-2027-02-28" not in ids and "sim-2027-03-31-grey" not in ids and "w10-class" in ids
    prof = await j(await s.c.get("/api/registry/timetable?from=2027-02-28&to=2027-03-31", headers=hdr(PROF)))
    pids = [x["id"] for x in prof["slots"]]
    assert "prep-2027-02-28" in pids and "sim-2027-03-31-grey" in pids and "w01-class" not in pids
    w10 = next(x for x in prof["slots"] if x["id"] == "w10-class")
    assert w10["starts_at"] == "2027-03-22T17:30:00-04:00" and w10["state"] == "now"


async def test_slot_editing_copy_overlap_and_audit(s):
    new = {"id": "lab-extra", "date": "2027-01-21", "start": "18:00", "end": "20:00", "kind": "open-lab", "class": CLS}
    await j(await s.c.post("/api/registry/timetable/slots", headers=s.w(PROF), json=new), 201)
    cp = await j(await s.c.post("/api/registry/timetable/copy", headers=s.w(PROF), json={"slot": "lab-extra", "weeks": [1, 8]}))
    assert cp["added"] == ["lab-extra-2027-01-28", "lab-extra-2027-03-18"]
    clash = {"id": "clash", "date": "2027-03-22", "start": "19:00", "end": "21:00", "kind": "sim", "class": CLS}
    r = await s.c.post("/api/registry/timetable/slots", headers=s.w(PROF), json=clash)
    assert r.status == 409 and (await r.json())["error"] == "overlap"
    r = await s.c.put("/api/registry/timetable/slots/lab-extra", headers=s.w(PROF), json={**new, "end": "17:00"})
    assert r.status == 400
    await j(await s.c.delete("/api/registry/timetable/slots/lab-extra", headers=s.w(PROF)))
    acts = [a["action"] for a in s.store.audit_tail()]
    assert acts[-3:] == ["timetable.add", "timetable.copy", "timetable.remove"]


async def test_import_from_the_course_schedule_dry_run_then_apply(s):
    if not s.reg.schedule_path.is_file():
        pytest.skip("WP1 schedule.yaml not present")
    dry = await j(await s.c.post("/api/registry/timetable/import", headers=s.w(PROF), json={}))
    assert dry["dry_run"] and "w10-class" in dry["replaces"] and any(x.get("draft") for x in dry["slots"])
    done = await j(await s.c.post("/api/registry/timetable/import?apply=1", headers=s.w(PROF), json={}))
    assert done["imported"] == len(dry["slots"])


async def test_extend_and_session_flags(s):
    out = await j(await s.c.post("/api/registry/admin/platform/extend", headers=s.w(PROF), json={"minutes": 30}))
    assert out["extend"]["until"] == "2027-03-23T01:10:00Z" and "sim" in out["extend"]["vms"]
    await j(await s.c.post("/api/registry/admin/platform/session", headers=s.w(PROF), json={"running": True}))
    plat = await j(await s.c.get("/api/registry/admin/platform", headers=hdr(PROF)))
    assert plat["control"]["session"]["running"] and plat["ground_off_at"] == "2027-03-23T01:10:00Z"
    assert plat["cost"]["months"]


# ── class lists, people, batches ──────────────────────────────────────

async def test_class_list_dry_run_then_apply_and_people_editing(s, caplog):
    caplog.set_level(logging.INFO, logger="c2o_registry")
    csv = ("Prénom,Nom,Courriel,Langue,Niveau,Numéro d'étudiant\n"
           "Inès,Haddad,ines.haddad@example.org,fr,2e cycle,300999111\n"        # already in the class
           "Théo,Lefèvre,theo.l@example.org,fr,1er cycle,300999112\n"
           "Sam,Lee,sam.c@example.org,en,ug,300999113\n").encode()
    def form():
        f = FormData(); f.add_field("file", csv, filename="classe.csv", content_type="text/csv"); return f
    dry = await j(await s.c.post(f"/api/registry/admin/classes/{CLS}/import", headers=s.w(PROF), data=form()))
    assert [r["status"] for r in dry["rows"]] == ["exists", "new", "check"]
    assert dry["rows"][2]["account"] == "sam.lee3@c2o.live"
    assert s.store.audit_tail() == []
    done = await j(await s.c.post(f"/api/registry/admin/classes/{CLS}/import?apply=1", headers=s.w(PROF), data=form()))
    assert done["added"] == ["theo-lefevre", "sam-lee3"]
    cls = s.store.get_class(CLS)
    assert "300999112" not in json.dumps(cls)
    assert "theo-lefevre" in cls["design"]["roles"]["customer"]
    for rec in caplog.records:                                  # logs: account hashes only
        assert "@" not in rec.getMessage() and "Lefèvre" not in rec.getMessage()
    r = await s.c.put(f"/api/registry/admin/classes/{CLS}/people/theo-lefevre", headers=s.w(PROF), json={"level": "grad"})
    assert (await r.json())["level"] == "grad"
    r = await s.c.delete(f"/api/registry/admin/classes/{CLS}/people/ngozi-okafor", headers=s.w(PROF))
    assert (await r.json())["account_state"] == "active"
    cls = s.store.get_class(CLS)
    assert "ngozi-okafor" not in json.dumps(cls["ops"]) + json.dumps(cls["design"]) + json.dumps(cls["teams"])


async def test_batch_is_signed_has_no_contact_and_the_cli_accepts_only_it(s, tmp_path):
    await j(await s.c.post(f"/api/registry/admin/classes/{CLS}/people", headers=s.w(PROF),
                           json={"given": "Maëlys", "family": "Côté-Roy", "lang": "fr", "contact": "mcr@example.org"}), 201)
    r = await s.c.post(f"/api/registry/admin/classes/{CLS}/batches", headers=s.w(PROF), json={})
    b = await j(r, 201)
    assert [(a["account"], a["lang"]) for a in b["accounts"]] == [("maelys.cote-roy@c2o.live", "fr")]
    assert "example.org" not in json.dumps(b) and "password" not in json.dumps(b)
    assert batches.verify(b, KEY)
    rows = registry_cli.check_batch(b, KEY, "c2o.live")           # the Mac side agrees on the signature
    assert rows[0]["account"] == b["accounts"][0]["account"]
    tampered = json.loads(json.dumps(b)); tampered["accounts"][0]["role"] = "student"; tampered["accounts"][0]["account"] = "x.y@c2o.live"
    with pytest.raises(SystemExit):
        registry_cli.check_batch(tampered, KEY, "c2o.live")
    evil = batches.sign({**b, "accounts": [{**b["accounts"][0], "role": "instructor"}]}, KEY)
    with pytest.raises(SystemExit):
        registry_cli.check_batch(evil, KEY, "c2o.live")
    again = await s.c.post(f"/api/registry/admin/classes/{CLS}/batches", headers=s.w(PROF), json={})
    assert again.status == 409                                       # everyone is prepared now
    got = await s.c.get(f"/api/registry/admin/batches/{b['id']}", headers=hdr(PROF))
    assert (await got.json())["sig"] == b["sig"]


async def test_accounts_snapshot_updates_states_and_the_cap_warning(s):
    accts = {p["account"]: {"suspended": False, "twosv": p["id"] != "wei-zhang"} for p in s.store.get_class(CLS)["people"]}
    accts.update({f"old{i}@c2o.live": {"suspended": True, "twosv": False} for i in range(22)})
    s.store._write("accounts.json", {"c2o_registry": 1, "kind": "accounts", "read_at": "2027-01-05T15:00:00Z",
                                     "cap": 50, "accounts": accts})
    a = await j(await s.c.get("/api/registry/admin/accounts", headers=hdr(PROF)))
    assert a["count"] == 48 and a["suspended"] == 22
    people = {p["id"]: p for p in (await j(await s.c.get(f"/api/registry/admin/classes/{CLS}/people", headers=hdr(PROF))))["people"]}
    assert people["hana-yilmaz"]["account_state"] == "active" and people["wei-zhang"]["twosv"] is False
    csv = b"first,last\nNew,Person\nOther,Person\nThird,Person\n"
    f = FormData(); f.add_field("file", csv, filename="x.csv")
    dry = await j(await s.c.post(f"/api/registry/admin/classes/{CLS}/import", headers=s.w(PROF), data=f))
    assert dry["seats"] == {"cap": 50, "used": 48, "adding": 3, "after": 51}


async def test_fixture_mode_answers_and_refuses_writes(tmp_path):
    st = Setup(tmp_path, fixture_mode=True)
    c = TestClient(TestServer(st.app)); await c.start_server()
    try:
        me = await j(await c.get("/api/registry/me", headers=hdr("sam.lee2@c2o.live")))
        assert me["person"]["level"] == "grad"
        r = await c.put(f"/api/registry/classes/{CLS}/teams", headers=st.w(PROF), json={})
        assert r.status == 409 and (await r.json())["error"] == "fixture-read-only"
    finally:
        await c.close()


def test_fixture_is_up_to_date_and_invented():
    assert fixture.main(["--check"]) == 0
    doc = json.loads((ROOT / "shared" / "registry_fixture.json").read_text(encoding="utf-8"))
    contacts = [p["contact"] for c in doc["classes"] for p in c["people"]]
    assert all(c.endswith("@example.org") for c in contacts) and len(contacts) == 26
    assert {p["lang"] for p in doc["classes"][0]["people"]} == {"en", "fr"}
    assert {p["level"] for p in doc["classes"][0]["people"]} == {"ug", "grad"}


def test_store_writes_are_atomic_private_and_keep_history(tmp_path):
    st = store_mod.Store(tmp_path / "r")
    from c2o_registry import model
    st.create_class(model.new_class("demo-class", "Demo"), "a@c2o.live")
    for i in range(25):
        st.update_class("demo-class", lambda c: c.update(title={"en": f"t{i}", "fr": "t"}), by="a@c2o.live", action="x")
    f = tmp_path / "r" / "classes" / "demo-class.json"
    assert oct(f.stat().st_mode & 0o777) == "0o600" and oct((tmp_path / "r").stat().st_mode & 0o777) == "0o700"
    assert len(list((tmp_path / "r" / "history").glob("classes__demo-class.json.*"))) == store_mod.HISTORY
    assert st.get_class("demo-class")["rev"] == 26 and not list((tmp_path / "r" / "classes").glob(".*tmp"))
    assert json.loads(f.read_text())["c2o_registry"] == 1


def test_portal_serves_the_registry(tmp_path, monkeypatch):
    monkeypatch.setenv("SMO_REGISTRY_FIXTURE", str(ROOT / "shared" / "registry_fixture.json"))
    import importlib.util
    spec = importlib.util.spec_from_file_location("_reg_portal", ROOT / "sim" / "tools" / "portal.py")
    mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] = mod; spec.loader.exec_module(mod)
    app = mod.create_app(mod.Config())
    paths = {r.resource.canonical for r in app.router.routes() if r.resource is not None}
    assert {"/api/registry/me", "/api/registry/now", "/admin/{section}"} <= paths
