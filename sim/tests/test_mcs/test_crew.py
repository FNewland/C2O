"""Class crews (WP5, winter 2027): seats from the class registry, several
operators at one position, observers who cannot command, comments private to
the observer and the instructor, exports, pause, the gate outside a slot.

Everyone is from the shared invented fixture (shared/registry_fixture.json).
"""
from __future__ import annotations

import asyncio
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

from smo_common.config.schemas import MCSDisplayConfig
from smo_common.web.iap_jwt import IapVerifier, KeySet
from smo_mcs import crew as C
from smo_mcs.crew_http import crew_gate
from smo_mcs.seats_http import SeatService, register_seat_routes
from tests.iap_test_keys import AUD_OPS, AUD_SIM, FakeIap

SIM = Path(__file__).resolve().parents[2]
CONFIG_DIR = SIM / "configs" / "eosat1"
FIXTURE = SIM.parent / "shared" / "registry_fixture.json"
POSITIONS = ["flight_director", "eps_tcs", "aocs", "ttc", "payload_ops", "fdir_systems", "propulsion"]
PROF = "instructor.demo@c2o.live"
NGOZI = "ngozi.okafor@c2o.live"        # Garnet: FDIR / Systems and Propulsion
AISHA = "aisha.rahman@c2o.live"        # Grey FD operator; observes Garnet FD
SOFIA = "sofia.rossi@c2o.live"         # Grey Propulsion operator
WEI, CHLOE, SIOBHAN = ("wei.zhang@c2o.live", "chloe.berube@c2o.live", "siobhan.oneill@c2o.live")
SAM = "sam.lee@c2o.live"               # Grey TT&C operator; observes Garnet TT&C
ETIENNE = "etienne.gagnon@c2o.live"    # Garnet FD operator
W10 = "2027-03-22T21:40:00Z"           # week 10, 17:40 in Ottawa: Garnet on console
W09 = "2027-03-15T22:00:00Z"           # week 9 walkthrough: both teams command
OUTSIDE = "2027-03-23T15:00:00Z"       # no slot

pytestmark = pytest.mark.skipif(not FIXTURE.is_file(), reason="registry fixture not present")


def _source(now: str):
    return C.RegistrySource(fixture=FIXTURE, fixed_now=now)


def _resolve(account, now, plan=None, control=None, outside="registry", instructor=False):
    src = _source(now)
    return C.resolve(src.mods, src.snapshot(), account, instructor=instructor, at=src.now(),
                     control=control or {}, plan=plan or {}, positions=POSITIONS, outside=outside)


# ═══════════════════════════════════════════════ seat resolution ═══

def test_week10_operator_with_two_positions():
    c = _resolve(NGOZI, W10)
    assert c["access"] == "crew" and c["team"] == "garnet"
    assert [(s["position"], s["role"], s["team"]) for s in c["seats"]] == [
        ("fdir_systems", "operator", "garnet"), ("propulsion", "operator", "garnet")]
    assert c["slot"]["id"] == "w10-class" and c["console"]["aocs"] == ["garnet"]


def test_week10_observing_team_observes_the_matching_position():
    a = _resolve(AISHA, W10)
    assert a["access"] == "crew" and a["team"] == "grey"
    assert [(s["position"], s["role"], s["team"]) for s in a["seats"]] == [
        ("flight_director", "observer", "garnet")]
    s = _resolve(SOFIA, W10)
    assert [(x["position"], x["role"], x["team"]) for x in s["seats"]] == [
        ("propulsion", "observer", "garnet")]


def test_week9_mixed_crew_from_the_instructors_plan():
    plan = {"slot": "w09-class", "console": {"flight_director": ["grey"], "ttc": ["grey"],
                                             "payload_ops": ["grey"]}}
    assert [(x["position"], x["role"]) for x in _resolve(AISHA, W09, plan)["seats"]] == [
        ("flight_director", "operator")]
    assert [(x["position"], x["role"], x["team"]) for x in _resolve(ETIENNE, W09, plan)["seats"]] == [
        ("flight_director", "observer", "grey")]
    assert [(x["position"], x["role"]) for x in _resolve(WEI, W09, plan)["seats"]] == [
        ("ttc", "observer")]
    assert [(x["position"], x["role"]) for x in _resolve(NGOZI, W09, plan)["seats"]] == [
        ("fdir_systems", "operator"), ("propulsion", "operator")]
    # without a plan both teams command (walkthrough)
    assert _resolve(SAM, W09)["seats"][0] == {"team": "grey", "position": "ttc", "role": "operator"}
    # a plan made for another slot is ignored
    old = {"slot": "w08-class", "console": {"flight_director": ["grey"]}}
    assert _resolve(ETIENNE, W09, old)["seats"][0]["role"] == "operator"


def test_week9_mixed_crew_prepared_in_the_timetable(tmp_path):
    """The slot's own console plan (sim.console, set in the admin timetable) is the starting plan;
    the instructor's live plan still wins for a position it names."""
    doc = json.loads(FIXTURE.read_text(encoding="utf-8"))
    w9 = next(x for x in doc["timetable"]["slots"] if x["id"] == "w09-class")
    w9["sim"]["console"] = {"flight_director": "grey", "ttc": "grey", "payload_ops": "grey"}
    fx = tmp_path / "fixture.json"
    fx.write_text(json.dumps(doc), encoding="utf-8")
    src = C.RegistrySource(fixture=fx, fixed_now=W09)

    def seats(account, plan=None):
        c = C.resolve(src.mods, src.snapshot(), account, instructor=False, at=src.now(), control={},
                      plan=plan or {}, positions=POSITIONS)
        return [(x["position"], x["role"]) for x in c["seats"]], c["console"]
    s, console = seats(AISHA)
    assert s == [("flight_director", "operator")] and console["flight_director"] == ["grey"]
    assert console["aocs"] == ["garnet", "grey"]                 # not in the plan: both teams, as the slot says
    assert seats(ETIENNE)[0] == [("flight_director", "observer")]
    live = {"slot": "w09-class", "console": {"flight_director": ["garnet"]}}
    assert seats(ETIENNE, live)[0] == [("flight_director", "operator")]


def test_outside_a_slot_class_members_watch_and_the_setting_can_block():
    v = _resolve(NGOZI, OUTSIDE)
    assert v["access"] == "viewer" and v["seats"] == []
    assert _resolve(NGOZI, OUTSIDE, outside="blocked")["access"] == "none"
    assert _resolve("stranger@c2o.live", OUTSIDE, outside="view")["access"] == "none"
    assert _resolve(PROF, OUTSIDE, instructor=True)["access"] == "instructor"


def test_session_running_keeps_the_slot_after_its_end():
    late = "2027-03-23T00:45:00Z"          # 20:45, 15 minutes after the end
    assert _resolve(NGOZI, late)["slot"] is None
    ctl = {"session": {"running": True, "at": "2027-03-22T21:00:00Z"}}
    c = _resolve(NGOZI, late, control=ctl)
    assert c["slot"]["id"] == "w10-class" and c["overrun"] and c["access"] == "crew"


def test_no_registry_is_standalone(tmp_path):
    assert C.RegistrySource.from_env({"SMO_REGISTRY_DIR": str(tmp_path)}) is None
    assert C.RegistrySource.from_env({"SMO_CREW": "off", "SMO_REGISTRY_FIXTURE": str(FIXTURE)}) is None
    svc = SeatService(POSITIONS, sim_clock=time.time, env={"SMO_SEATS": "iap"}, mode="iap",
                      crew_source=None, ops_dir=tmp_path)
    assert svc.registry.authority is None and not svc.crew.active


# ════════════════════════════════════════════════ MCS over HTTP ═══

def _server(tmp_path, monkeypatch, iap, now=W10):
    from smo_mcs import server as srv_mod
    real = srv_mod.load_positions(CONFIG_DIR)
    monkeypatch.setenv("SMO_TM_ARCHIVE", str(tmp_path / "archive.db"))
    with patch("smo_mcs.server.load_mcs_displays", return_value=MCSDisplayConfig()), \
         patch("smo_mcs.server.load_positions", return_value=real), \
         patch("smo_mcs.server.load_tc_catalog", return_value=[]):
        server = srv_mod.MCSServer(config_dir=str(tmp_path / "cfg"), connect_host="localhost",
                                   connect_port=9999, http_port=0)
    env = {"SMO_SEATS": "iap", "SMO_INSTRUCTORS": PROF}
    verifier = IapVerifier([AUD_OPS, AUD_SIM], keys=KeySet.from_jwks(iap.jwks()))
    server._seats = SeatService(list(real), sim_clock=time.time, env=env, mode="iap",
                                verifier=verifier, crew_source=_source(now), ops_dir=tmp_path / "ops")
    server._seats.crew.context_provider = server._crew_context
    server._seats.crew.verification_rows = lambda: list(server._verification_log)
    w = MagicMock()
    w.is_closing.return_value = False
    w.drain = AsyncMock()
    server._tc_writer = w
    return server


def _app(server):
    app = web.Application(middlewares=[crew_gate(server._seats)])
    register_seat_routes(app, server._seats)
    r = app.router
    r.add_get("/", lambda req: web.Response(text="console"))
    r.add_post("/api/pus-command", server._handle_pus_command)
    r.add_get("/api/verification-log", server._handle_verification_log)
    r.add_post("/api/procedure/load", server._handle_proc_load)
    r.add_post("/api/go-nogo/poll", server._handle_go_nogo_poll)
    r.add_post("/api/go-nogo/respond", server._handle_go_nogo_respond)
    r.add_post("/api/alarms/{alarm_id}/ack", server._handle_alarm_ack)
    r.add_post("/api/console-log", server._handle_console_log_post)
    return app


async def _client(app):
    c = TestClient(TestServer(app))
    await c.start_server()
    return c


TC = {"service": 17, "subtype": 1, "data_hex": "", "name": "PING"}


@pytest.mark.asyncio
async def test_observer_cannot_command_server_side(tmp_path, monkeypatch):
    iap = FakeIap()
    server = _server(tmp_path, monkeypatch, iap)
    c = await _client(_app(server))
    try:
        A = iap.headers(AISHA)
        me = await (await c.get("/api/seats", headers=A)).json()
        assert me["me"]["view_positions"] == ["flight_director"]
        assert me["me"]["command_positions"] == [] and me["me"]["roles"]["flight_director"]["role"] == "observer"
        # a desk claim, a command naming the position, a command without one: all refused
        r = await c.post("/api/seats/claim", json={"position": "flight_director"}, headers=A)
        assert r.status == 403 and (await r.json())["code"] == "observer"
        r = await c.post("/api/pus-command", json={**TC, "position": "flight_director"}, headers=A)
        assert r.status == 403 and (await r.json())["code"] == "observer"
        r = await c.post("/api/procedure/load", json={"name": "x", "steps": []}, headers=A)
        assert r.status == 403 and (await r.json())["code"] == "observer"
        r = await c.post("/api/go-nogo/respond", json={"position": "flight_director", "response": "GO"},
                         headers=A)
        assert r.status == 403
        assert server._tc_writer.write.call_count == 0
        # preparing presence is for operators only
        r = await c.post("/api/seats/preparing", json={"position": "flight_director", "command": "X"},
                         headers=A)
        assert r.status == 403
    finally:
        await c.close()


@pytest.mark.asyncio
async def test_three_operators_share_ttc_one_command_key(tmp_path, monkeypatch):
    iap = FakeIap()
    server = _server(tmp_path, monkeypatch, iap)
    c = await _client(_app(server))
    try:
        H = {p: iap.headers(p) for p in (WEI, CHLOE, SIOBHAN, PROF)}
        for p in (WEI, CHLOE, SIOBHAN):
            j = await (await c.get("/api/seats", headers=H[p])).json()
            assert j["me"]["view_positions"] == ["ttc"] and j["me"]["operate_positions"] == ["ttc"]
        # three claim at once: exactly one gets the key
        rs = await asyncio.gather(*[c.post("/api/seats/claim", json={"position": "ttc"}, headers=H[p])
                                    for p in (WEI, CHLOE, SIOBHAN)])
        assert sorted(r.status for r in rs) == [200, 409, 409]
        holder = server._seats.registry.holder_of("ttc")
        others = [p for p in (WEI, CHLOE, SIOBHAN) if p != holder]
        # only the holder sends; the others are told who has the key
        r = await c.post("/api/pus-command", json=TC, headers=H[others[0]])
        j = await r.json()
        assert r.status == 403 and j["code"] == "not-commander"
        assert server._seats.registry.public_person(holder)["name"] in j["message"]
        r = await c.post("/api/pus-command", json=TC, headers=H[holder])
        assert r.status == 200, await r.text()
        # every operator may answer a poll and note something without the key
        r = await c.post("/api/console-log", json={"kind": "note", "text": "AOS heard", "position": "ttc"},
                         headers=H[others[1]])
        assert r.status == 200
        # "preparing" presence names the person
        r = await c.post("/api/seats/preparing", json={"position": "ttc", "command": "TX_ON"},
                         headers=H[others[0]])
        items = (await r.json())["presence"]["items"]
        assert items and items[0]["command"] == "TX_ON" and "@" not in items[0]["name"]
        # handover by request and answer
        await c.post("/api/seats/request", json={"position": "ttc"}, headers=H[others[0]])
        await c.post("/api/seats/answer", json={"position": "ttc", "accept": True}, headers=H[holder])
        assert server._seats.registry.holder_of("ttc") == others[0]
        # policy "any": all three send at once, each attributed to its person
        r = await c.post("/api/seats/crew/policy", json={"position": "ttc", "policy": "any"}, headers=H[PROF])
        assert r.status == 200
        n0 = server._tc_writer.write.call_count
        rs = await asyncio.gather(*[c.post("/api/pus-command", json={**TC, "name": f"PING_{i}"},
                                           headers=H[p]) for i, p in enumerate((WEI, CHLOE, SIOBHAN))])
        assert [r.status for r in rs] == [200, 200, 200]
        assert server._tc_writer.write.call_count == n0 + 3
        who = {row["name"]: row["person"] for row in list(server._verification_log)[:3]}
        assert set(who.values()) == {"Wei Zhang", "Chloé Bérubé", "Siobhán O'Neill"} or len(set(who.values())) == 3
        acts = [a for a in server._seats.crew.session().acts if a["kind"] == "tc"]
        assert {a["by"] for a in acts} == {WEI, CHLOE, SIOBHAN}
        assert all(a["team"] == "garnet" and a["role"] == "operator" and a["position"] == "ttc" for a in acts)
        # an observer of TT&C still cannot, whatever the policy
        r = await c.post("/api/pus-command", json=TC, headers=iap.headers(SAM))
        assert r.status == 403 and (await r.json())["code"] == "observer"
    finally:
        await c.close()


@pytest.mark.asyncio
async def test_one_person_two_positions_switches_without_signing_out(tmp_path, monkeypatch):
    iap = FakeIap()
    server = _server(tmp_path, monkeypatch, iap)
    c = await _client(_app(server))
    try:
        N = iap.headers(NGOZI)
        conn = (await (await c.post("/api/seats/connect", json={}, headers=N)).json())["conn_id"]
        N = {**N, "X-SMO-Screen": conn}
        for p in ("fdir_systems", "propulsion"):
            assert (await c.post("/api/seats/claim", json={"position": p}, headers=N)).status == 200
        j = await (await c.post("/api/seats/heartbeat", json={"conn_id": conn, "position": "propulsion"},
                                headers=N)).json()
        assert j["me"]["screen"]["active_position"] == "propulsion"
        assert j["me"]["crew"]["team"] == "garnet" and set(j["me"]["roles"]) == {"fdir_systems", "propulsion"}
        r = await c.post("/api/pus-command", json=TC, headers=N)
        assert r.status == 200
        assert server._verification_log[0]["position"] == "propulsion"
        assert server._verification_log[0]["team"] == "garnet"
        assert server._verification_log[0]["person"] == "Ngozi Okafor"
    finally:
        await c.close()


@pytest.mark.asyncio
async def test_comments_private_until_released_and_exports(tmp_path, monkeypatch):
    iap = FakeIap()
    server = _server(tmp_path, monkeypatch, iap)
    c = await _client(_app(server))
    try:
        A, E, P = iap.headers(AISHA), iap.headers(ETIENNE), iap.headers(PROF)
        bad = await c.post("/api/seats/comments", json={"position": "flight_director", "tag": "X",
                                                        "happened": "x"}, headers=A)
        assert bad.status == 400
        r = await c.post("/api/seats/comments", headers=A, json={
            "position": "flight_director", "tag": "C",
            "happened": "Poll called before TT&C reported lock",
            "did": "FD repeated the poll", "effect": "Thirty seconds lost"})
        assert r.status == 200, await r.text()
        cm = (await r.json())["comment"]
        assert cm["observed_team"] == "garnet" and cm["sim"] and cm["wall"]
        # an operator cannot comment and does not see it during the session
        r = await c.post("/api/seats/comments", json={"position": "flight_director", "tag": "C",
                                                      "happened": "x"}, headers=E)
        assert r.status == 403
        assert (await (await c.get("/api/seats/comments", headers=E)).json())["comments"] == []
        # the instructor sees it as it arrives
        allc = (await (await c.get("/api/seats/comments", headers=P)).json())["comments"]
        assert [x["happened"] for x in allc] == ["Poll called before TT&C reported lock"]
        # released to Garnet afterwards: Garnet sees it, Grey's other members do not
        assert (await c.post("/api/seats/comments/release", json={"team": "garnet"}, headers=P)).status == 200
        assert len((await (await c.get("/api/seats/comments", headers=E)).json())["comments"]) == 1
        assert (await (await c.get("/api/seats/comments", headers=iap.headers(SOFIA))).json())["comments"] == []
        assert (await c.post("/api/seats/comments/release", json={"team": "garnet"}, headers=E)).status == 403
        # exports: print-ready EN and FR, JSON and CSV
        h = await (await c.get("/api/seats/export/observation?lang=en", headers=A)).text()
        assert "Observation log" in h and "Operators observed" in h and "tienne Gagnon" in h
        assert "Poll called before TT&amp;C reported lock" in h and "The moment I learned most" in h
        h = await (await c.get("/api/seats/export/observation?lang=fr", headers=A)).text()
        assert "Journal d’observation" in h and "Poste observé</b>&nbsp;: " in h and "Direction de vol" in h
        j = json.loads(await (await c.get("/api/seats/export/observation?format=json", headers=A)).text())
        assert j["schema"] == "c2o.observation-log/1" and j["week"] == "W10" and j["family"] == "Rahman"
        assert j["comments"][0]["tag"] == "C" and j["delete_after"] >= "2027-05"
        r = await c.get("/api/seats/export/observation?format=csv", headers=A)
        assert 'filename="ON27_W10_OBS_Rahman_Aisha.csv"' in r.headers["Content-Disposition"]
        # someone else's log: instructors only
        assert (await c.get(f"/api/seats/export/observation?person={AISHA}", headers=E)).status == 403
        assert (await c.get(f"/api/seats/export/observation?person={AISHA}", headers=P)).status == 200
        # comments survive an MCS restart (same folder)
        again = C.OpsSessions(tmp_path / "ops")
        again.load()
        assert any(s.comments for s in again.sessions.values())
    finally:
        await c.close()


@pytest.mark.asyncio
async def test_console_log_export_and_pause(tmp_path, monkeypatch):
    iap = FakeIap()
    server = _server(tmp_path, monkeypatch, iap)
    c = await _client(_app(server))
    try:
        N, P = iap.headers(NGOZI), iap.headers(PROF)
        await c.post("/api/seats/claim", json={"position": "fdir_systems"}, headers=N)
        assert (await c.post("/api/pus-command", json=TC, headers=N)).status == 200
        await c.post("/api/console-log", json={"kind": "note", "text": "OBC time checked",
                                               "position": "fdir_systems"}, headers=N)
        # pause for the break: no telecommand from students; the instructor still may
        assert (await c.post("/api/seats/crew/pause", json={"on": True}, headers=P)).status == 200
        r = await c.post("/api/pus-command", json=TC, headers=N)
        assert r.status == 409 and (await r.json())["code"] == "paused"
        assert (await c.post("/api/seats/crew/pause", json={"on": False}, headers=N)).status == 403
        assert (await c.post("/api/seats/crew/pause", json={"on": False}, headers=P)).status == 200
        assert (await c.post("/api/pus-command", json=TC, headers=N)).status == 200
        h = await (await c.get("/api/seats/export/console?lang=en", headers=N)).text()
        assert "Console log" in h and "Command sent: PING" in h and "OBC time checked" in h
        h = await (await c.get("/api/seats/export/console?lang=fr", headers=N)).text()
        assert "Journal de console" in h and "Télécommande envoyée" in h
        j = json.loads(await (await c.get("/api/seats/export/console?format=json", headers=N)).text())
        assert j["schema"] == "c2o.console-log/1" and [r["kind"] for r in j["records"]].count("tc") == 2
    finally:
        await c.close()


@pytest.mark.asyncio
async def test_gate_outside_the_slot(tmp_path, monkeypatch):
    iap = FakeIap()
    server = _server(tmp_path, monkeypatch, iap, now=OUTSIDE)
    c = await _client(_app(server))
    try:
        N = iap.headers(NGOZI)
        # default (registry: class may watch): the console opens, read-only
        assert (await c.get("/", headers=N)).status == 200
        r = await c.post("/api/console-log", json={"kind": "note", "text": "x"}, headers=N)
        assert r.status == 403 and (await r.json())["code"] == "read-only"
        # the owner's setting: blocked outside a slot
        server._seats.crew.outside = "blocked"
        server._seats.crew._cache.clear()
        r = await c.get("/?lang=fr", headers=N)
        assert r.status == 403 and "Ce n’est pas votre séance" in await r.text()
        assert "Semaine 11" in await r.text()
        r = await c.get("/api/verification-log", headers=N)
        assert r.status == 403 and (await r.json())["code"] == "not-in-slot"
        # the seat board and the person's own logbook stay reachable; instructors pass
        assert (await c.get("/api/seats", headers=N)).status == 200
        assert (await c.get("/", headers=iap.headers(PROF))).status == 200
    finally:
        await c.close()


def test_observer_voice_token_is_listen_only():
    pytest.importorskip("livekit.api")
    from smo_mcs.voice import Caller, Settings, load_voice_loops, mint
    cfg = load_voice_loops(CONFIG_DIR)
    st = Settings.from_env({"LIVEKIT_URL": "wss://voice.example", "LIVEKIT_API_KEY": "key",
                            "LIVEKIT_API_SECRET": "s" * 40})
    who = Caller(who=AISHA, name="Aisha Rahman", verified=True, instructor=False)
    op = mint(cfg, st, who, "flight_director")
    ob = mint(cfg, st, who, "flight_director", listen_only=True)
    assert any(lp["access"] == "TALK" for lp in op["loops"])
    assert ob["listen_only"] and all(lp["access"] != "TALK" for lp in ob["loops"])
    assert [lp["id"] for lp in ob["loops"]] == [lp["id"] for lp in op["loops"]]


def test_session_files_are_deleted_after_their_stated_date(tmp_path, monkeypatch):
    monkeypatch.delenv("SMO_LOGBOOK_KEEP_UNTIL", raising=False)
    clk = [datetime(2027, 3, 22, 22, 0, tzinfo=timezone.utc)]
    st = C.OpsSessions(tmp_path, env={}, clock=lambda: clk[0])
    s = st.session("w10-class", slot={"id": "w10-class", "date": "2027-03-22"}, term_end="2027-04-14")
    assert s.meta["delete_after"] == "2027-05-14T23:59:59Z"       # 30 days after the term
    s2 = st.session("local-2027-03-25", slot=None, term_end=None)
    assert s2.meta["delete_after"].startswith("2027-04-05")       # 14 days
    clk[0] = datetime(2027, 4, 10, tzinfo=timezone.utc)
    assert st.purge() == 1 and (tmp_path / "w10-class.jsonl").exists()
    monkeypatch.setenv("SMO_LOGBOOK_KEEP_UNTIL", "2027-06-30")
    assert C.OpsSessions(tmp_path, env={"SMO_LOGBOOK_KEEP_UNTIL": "2027-06-30"},
                         clock=lambda: datetime(2027, 6, 1, tzinfo=timezone.utc)).purge() == 0
