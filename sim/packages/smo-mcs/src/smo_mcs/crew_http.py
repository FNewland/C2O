"""Class crews over HTTP (WP5, winter 2027): seats from the registry,
commanding with several operators, observers and their comments, the
session controls and the gate outside a person's slot.

Everything is under ``/api/seats/…`` so that it travels the same way as the
seat board: the instructor console at sim.<domain> reaches it through the GSG
on the ground (``smo_link.gateway._h_seats``), never over the space link.

Routes (all JSON unless an export format is asked for)::

    GET  /api/seats/crew                  me: team, seats, slot, console plan, pause; who is
                                          at my positions; instructors: every seat
    POST /api/seats/crew/console          (instructor) teams on console, per position or all
    POST /api/seats/crew/policy           (instructor) one command key | any operator sends
    POST /api/seats/crew/pause            (instructor) pause for the break / resume
    POST /api/seats/crew/mark             (instructor) a breakpoint (re)loaded, into the journal
    POST /api/seats/preparing             "X is preparing a command" (operators)
    GET  /api/seats/comments              observer: own; instructor: all; operators: released
    POST /api/seats/comments              observer: one timed comment
    POST /api/seats/comments/delete       observer: one of their own
    POST /api/seats/comments/release      (instructor) release to the observed team, or take back
    GET  /api/seats/export/observation    the observer's log: ?format=html|json|csv&lang=en|fr
    GET  /api/seats/export/console        the operator's console log, same formats

Observer comments never travel on the console WebSocket (operators would see
them): the observer's own panel and the instructor console poll for them.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Optional

from aiohttp import web

from . import crew as C

logger = logging.getLogger(__name__)

_NO_STORE = {"Cache-Control": "no-store"}
PREPARING_TTL_S = 45.0
CREW_CACHE_S = 3.0


class CrewHub:
    """Crew state of one MCS: registry view, the instructor's session plan,
    presence at shared positions, comments and the attributed journal."""

    def __init__(self, svc, *, env: Mapping[str, str], sim_clock: Callable[[], float],
                 wall_clock: Optional[Callable[[], datetime]] = None,
                 source: Any = "env", sessions: Optional[C.OpsSessions] = None):
        self.svc = svc
        self.env = env
        self.sim_clock = sim_clock
        self.wall = wall_clock or (lambda: datetime.now(timezone.utc))
        self.source = C.RegistrySource.from_env(env) if source == "env" else source
        self.sessions = sessions or C.OpsSessions(env=env)
        o = str(env.get("SMO_CREW_OUTSIDE_SLOT", "registry") or "registry").strip().lower()
        self.outside = o if o in C.OUTSIDE else "registry"
        self.state_path = self.sessions.dir / "state.json"
        self.state = {"slot": None, "console": {}, "policy": {}, "paused": None}
        self._load_state()
        self._cache: dict[str, tuple[float, dict]] = {}
        self.preparing: dict[str, dict[str, dict]] = {}     # position -> pid -> item
        self.context_provider: Callable[[], dict] = lambda: {}
        self.on_presence: Optional[Callable[[dict], Any]] = None
        if self.source is not None:
            logger.info("Crews: class registry from %s (%s); outside a slot: %s",
                        getattr(self.source, "kind", "?"),
                        getattr(getattr(self.source, "store", None), "root", ""), self.outside)

    # ── persistence of the instructor's plan ──
    def _load_state(self) -> None:
        try:
            d = json.loads(self.state_path.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                self.state.update({k: d.get(k) for k in self.state if k in d})
        except (OSError, ValueError):
            pass

    def _save_state(self) -> None:
        try:
            self.sessions._ensure_dir()
            tmp = self.state_path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.state), encoding="utf-8")
            os.chmod(tmp, 0o600)
            tmp.replace(self.state_path)
        except OSError as e:
            logger.warning("crew: could not save the session plan: %s", e)
        self._cache.clear()

    @property
    def active(self) -> bool:
        return self.source is not None

    # ── who is what ──
    def _instructor(self, pid: str) -> bool:
        p = self.svc.registry.persons.get(pid)
        return bool(p and p.instructor)

    def crew_for(self, pid: Optional[str], *, instructor: Optional[bool] = None) -> dict:
        ins = self._instructor(pid or "") if instructor is None else bool(instructor)
        if self.source is None:
            return C.standalone(pid, instructor=ins)
        key = f"{pid}|{int(ins)}"
        hit = self._cache.get(key)
        if hit and time.monotonic() - hit[0] < CREW_CACHE_S:
            return hit[1]
        try:
            snap = self.source.snapshot()
            at = self.source.now()
            out = C.resolve(self.source.mods, snap, pid if pid and "@" in pid else None,
                            instructor=ins, at=at, control=self.source.control(),
                            plan=self.state, positions=self.svc.positions, outside=self.outside)
        except Exception as e:  # noqa: BLE001 -- a broken registry file never stops the console
            logger.warning("crew: registry unreadable (%s): read-only for students", e)
            out = C.standalone(pid, instructor=ins)
            out["access"] = "instructor" if ins else "viewer"
            out["mode"] = "registry-error"
        self._cache[key] = (time.monotonic(), out)
        return out

    def slot(self) -> Optional[dict]:
        if self.source is None:
            return None
        try:
            cur, overrun = C.slot_in_force(self.source.mods, self.source.snapshot(),
                                           self.source.now(), self.source.control())
            return C._slot_view(self.source.mods, cur, self.source.now()) if cur else None
        except Exception:  # noqa: BLE001
            return None

    # CrewAuthority, for SeatRegistry
    def operator_positions(self, pid: str) -> list[str]:
        return [s["position"] for s in self.crew_for(pid).get("seats", []) if s["role"] == "operator"]

    def observer_positions(self, pid: str) -> list[str]:
        c = self.crew_for(pid)
        if c.get("access") == "viewer":
            return []
        return [s["position"] for s in c.get("seats", []) if s["role"] == "observer"]

    def policy(self, position: str) -> str:
        p = (self.state.get("policy") or {}).get(position)
        return p if p in C.POLICIES else "one"

    def paused(self) -> bool:
        return bool((self.state.get("paused") or {}).get("on"))

    def may_hold(self, pid: str, position: str) -> Optional[str]:
        c = self.crew_for(pid)
        if any(s["position"] == position and s["role"] == "operator" for s in c.get("seats", [])):
            return None
        if any(s["position"] == position for s in c.get("seats", [])):
            return "observer"
        return "not-crew"

    def role_at(self, pid: str, position: str) -> Optional[dict]:
        for s in self.crew_for(pid).get("seats", []):
            if s["position"] == position:
                return s
        return None

    # ── the session (one per slot; a laptop day without a slot) ──
    def session(self) -> C.Session:
        slot = self.slot()
        term_end = None
        if slot and self.source is not None:
            cls = (self.source.snapshot().get("classes") or {}).get(slot.get("class")) or {}
            term_end = (cls.get("term") or {}).get("ends")
        key = slot["id"] if slot else "local-" + self.wall().astimezone().date().isoformat()
        return self.sessions.session(key, slot=slot, term_end=term_end)

    def context(self) -> dict:
        try:
            return dict(self.context_provider() or {})
        except Exception:  # noqa: BLE001
            return {}

    def journal(self, kind: str, *, pid: str, name: str, position: str, **detail) -> None:
        """One attributed line (command, procedure step, acknowledgement, poll answer, note)."""
        try:
            seat = self.role_at(pid, position) if self.source is not None else None
            team = (seat or {}).get("team") or self.crew_for(pid).get("team")
            role = (seat or {}).get("role") or ("instructor" if self._instructor(pid) else None)
            self.sessions.record(self.session(), C.new_act(
                kind=kind, by=pid, name=name, team=team, role=role, position=position,
                wall=self.wall(), sim=float(self.sim_clock()), **detail))
        except Exception as e:  # noqa: BLE001 -- the journal never blocks a command
            logger.debug("crew journal: %s", e)

    # ── presence: preparing a command ──
    def set_preparing(self, pid: str, name: str, position: str, *, command: str, armed: bool,
                      on: bool) -> dict:
        lst = self.preparing.setdefault(position, {})
        if on:
            lst[pid] = {"name": name, "command": C._clean(command, 60), "armed": bool(armed),
                        "since": time.time()}
        else:
            lst.pop(pid, None)
        return self.presence(position)

    def presence(self, position: str) -> dict:
        now = time.time()
        lst = self.preparing.get(position, {})
        for k in [k for k, v in lst.items() if now - v["since"] > PREPARING_TTL_S]:
            del lst[k]
        return {"type": "crew_presence", "position": position,
                "items": [{"name": v["name"], "command": v["command"], "armed": v["armed"]}
                          for v in lst.values()]}


# ════════════════════════════════════════════════════════ views ═══

def _name_of(snap_cls: dict, pid: str) -> str:
    for p in snap_cls.get("people") or []:
        if p.get("id") == pid:
            return f"{p.get('given', '')} {p.get('family', '')}".strip()
    return pid


def roster(hub: CrewHub, *, for_instructor: bool, positions: Optional[list[str]] = None) -> list[dict]:
    """Who sits where in the slot in force: per position, the console teams and, per team,
    operators and observers with presence (and the key holder). Participants get only the
    positions they sit at."""
    if hub.source is None:
        return []
    slot = hub.slot()
    snap = hub.source.snapshot()
    cls = (snap.get("classes") or {}).get((slot or {}).get("class")) if slot else None
    if cls is None:
        if not for_instructor:
            return []
        cls = next(iter((snap.get("classes") or {}).values()), None)
        if cls is None:
            return []
    console = C.effective_console(slot, hub.state, hub.svc.positions)
    acct = {p["id"]: str(p.get("account") or "").lower() for p in cls.get("people") or []}
    reg = hub.svc.registry
    out = []
    for pos in positions or hub.svc.positions:
        holder = reg.holder_of(pos)
        row = {"position": pos, "console": console.get(pos, []), "policy": hub.policy(pos),
               "key": reg.public_person(holder)["name"] if holder else None, "teams": {}}
        for team in C.TEAMS:
            d = ((cls.get("ops") or {}).get(team) or {}).get(pos) or {}
            people = []
            for role in ("operators", "observers"):
                for pid in d.get(role, []):
                    a = acct.get(pid, "")
                    on = bool(a) and any(c.person_id == a for c in reg.conns.values())
                    people.append({"id": pid, "name": _name_of(cls, pid), "role": role[:-1],
                                   "connected": on, "presence": reg.presence(a) if on else "away",
                                   "key": bool(a and holder == a and role == "operators")})
            row["teams"][team] = people
        out.append(row)
    return out


# ════════════════════════════════════════════════════════ routes ═══

def register_crew_routes(app: web.Application, svc) -> None:
    from .seats_http import SeatHttpError
    from . import crew_export as X
    hub: CrewHub = svc.crew

    def ok(payload, status=200):
        return web.json_response(payload, status=status, headers=_NO_STORE)

    def guard(fn):
        async def h(request):
            try:
                return await fn(request)
            except SeatHttpError as e:
                return e.response()
        h.__name__ = fn.__name__
        return h

    async def body_of(request) -> dict:
        if request.content_type != "application/json":
            raise SeatHttpError(415, "json", "Send application/json")
        if (request.content_length or 0) > 16384:
            raise SeatHttpError(413, "too-large", "Request too large")
        try:
            b = await request.json()
        except ValueError:
            raise SeatHttpError(400, "json", "Body is not JSON") from None
        if not isinstance(b, dict):
            raise SeatHttpError(400, "json", "Body must be an object")
        return b

    async def who(request):
        """(identity, crew) of the caller; seats off: the laptop instructor or nobody."""
        if not svc.enforced:
            ins = svc._local_instructor(request)
            return None, C.standalone(None, instructor=ins)
        ident = await svc.person(request)
        return ident, hub.crew_for(ident.person_id, instructor=ident.instructor)

    def session_view(s: C.Session) -> dict:
        return {"key": s.key, "title": s.meta.get("title"), "delete_after": s.meta.get("delete_after"),
                "released": dict(s.released)}

    @guard
    async def get_crew(request):
        ident, crew = await who(request)
        s = hub.session()
        instr = crew.get("access") == "instructor"
        mine = [x["position"] for x in crew.get("seats", [])]
        payload = {"active": hub.active, "outside_slot": hub.outside, "me": crew,
                   "plan": {"console": crew.get("console") or C.effective_console(
                       hub.slot(), hub.state, svc.positions),
                       "policy": {p: hub.policy(p) for p in svc.positions},
                       "paused": hub.state.get("paused")},
                   "session": session_view(s),
                   "roster": roster(hub, for_instructor=instr, positions=None if instr else mine),
                   "presence": {p: hub.presence(p)["items"] for p in (svc.positions if instr else mine)}}
        ctx = hub.context()
        payload["phase"] = ctx.get("phase")
        payload["card"] = ctx.get("card")
        if instr:
            payload["slot"] = hub.slot()
        return ok(payload)

    async def need_instructor(request):
        return await svc.instructor(request)

    @guard
    async def set_console(request):
        b = await body_of(request)
        ins = await need_instructor(request)
        slot = hub.slot()
        if hub.state.get("slot") != (slot or {}).get("id"):
            hub.state.update({"slot": (slot or {}).get("id"), "console": {}})
        cons = dict(hub.state.get("console") or {})
        preset = b.get("preset")
        if preset in ("slot", "reset"):
            cons = {}
        elif preset in ("garnet", "grey", "both"):
            cons = {p: (list(C.TEAMS) if preset == "both" else [preset]) for p in svc.positions}
        else:
            pos = str(b.get("position") or "")
            if pos not in svc.positions:
                raise SeatHttpError(404, "unknown-position", "Unknown position {position}", position=pos[:40])
            teams = [t for t in C.TEAMS if t in (b.get("teams") or [])]
            if not teams:
                raise SeatHttpError(400, "teams", "Choose Garnet, Grey or both")
            cons[pos] = teams
        hub.state["console"] = cons
        hub._save_state()
        hub.journal("console", pid=ins.person_id, name=ins.name, position=str(b.get("position") or ""),
                    preset=str(preset or ""), teams=",".join(b.get("teams") or []))
        # desks held by people who are no longer operators there are freed
        for pos in svc.positions:
            h = svc.registry.holder_of(pos)
            if h and not hub._instructor(h) and hub.may_hold(h, pos):
                svc.registry.vacate(ins.person_id, pos)
        return ok({"status": "ok", "console": C.effective_console(slot, hub.state, svc.positions)})

    @guard
    async def set_policy(request):
        b = await body_of(request)
        ins = await need_instructor(request)
        pol = str(b.get("policy") or "")
        if pol not in C.POLICIES:
            raise SeatHttpError(400, "policy", "Policy must be one or any")
        targets = svc.positions if b.get("position") in (None, "", "all") else [str(b["position"])]
        for p in targets:
            if p not in svc.positions:
                raise SeatHttpError(404, "unknown-position", "Unknown position {position}", position=p[:40])
            hub.state.setdefault("policy", {})[p] = pol
        hub._save_state()
        hub.journal("policy", pid=ins.person_id, name=ins.name, position=",".join(targets), policy=pol)
        return ok({"status": "ok", "policy": {p: hub.policy(p) for p in svc.positions}})

    @guard
    async def set_pause(request):
        b = await body_of(request)
        ins = await need_instructor(request)
        on = bool(b.get("on"))
        hub.state["paused"] = {"on": on, "by": ins.name, "at": C._iso(hub.wall()),
                               "sim": float(hub.sim_clock())} if on else None
        hub._save_state()
        hub.journal("pause" if on else "resume", pid=ins.person_id, name=ins.name, position="")
        if hub.on_presence:
            await _maybe_await(hub.on_presence({"type": "crew_pause", "paused": hub.state["paused"]}))
        return ok({"status": "ok", "paused": hub.state["paused"]})

    @guard
    async def mark(request):
        b = await body_of(request)
        ins = await need_instructor(request)
        kind = str(b.get("kind") or "")
        if kind not in ("breakpoint", "failure", "note"):
            raise SeatHttpError(400, "kind", "kind must be breakpoint, failure or note")
        hub.journal(kind, pid=ins.person_id, name=ins.name, position="",
                    label=str(b.get("name") or b.get("label") or ""))
        return ok({"status": "ok"})

    @guard
    async def preparing(request):
        b = await body_of(request)
        ident, crew = await who(request)
        if ident is None:
            return ok({"status": "ignored"})
        pos = str(b.get("position") or "")
        if pos not in svc.registry.operate_positions(ident.person_id) and not ident.instructor:
            raise SeatHttpError(403, "observer", "Only an operator of {position} prepares its commands",
                                position=pos[:40])
        msg = hub.set_preparing(ident.person_id, ident.name, pos, command=str(b.get("command") or ""),
                                armed=bool(b.get("armed")), on=bool(b.get("on", True)))
        if hub.on_presence:
            await _maybe_await(hub.on_presence(msg))
        return ok({"status": "ok", "presence": msg})

    # ── comments ──
    def visible_comments(s: C.Session, ident, crew) -> list[dict]:
        allc = sorted(s.comments.values(), key=lambda c: c["wall"])
        if crew.get("access") == "instructor":
            return allc
        pid = ident.person_id if ident else None
        out = [c for c in allc if c.get("by") == pid]
        team = crew.get("team")
        if team and team in s.released:
            out += [c for c in allc if c.get("observed_team") == team and c.get("by") != pid]
        return sorted(out, key=lambda c: c["wall"])

    def public_comment(c: dict, *, mine: bool) -> dict:
        d = {k: c.get(k) for k in ("id", "name", "team", "observed_team", "position", "tag",
                                   "happened", "did", "effect", "wall", "sim", "card", "phase")}
        d["mine"] = mine
        return d

    @guard
    async def get_comments(request):
        ident, crew = await who(request)
        s = hub.session()
        try:
            since = request.query.get("since", "")
        except Exception:  # noqa: BLE001
            since = ""
        rows = [public_comment(c, mine=bool(ident and c.get("by") == ident.person_id))
                for c in visible_comments(s, ident, crew) if not since or c["wall"] > since]
        return ok({"session": session_view(s), "comments": rows,
                   "tags": {k: {"en": v[0], "fr": v[1]} for k, v in C.TAG_LABELS.items()}})

    @guard
    async def post_comment(request):
        b = await body_of(request)
        ident, crew = await who(request)
        if ident is None:
            raise SeatHttpError(409, "seats-off", "Comments need console seats (SMO_SEATS=iap or local)")
        pos = str(b.get("position") or "")
        seat = next((x for x in crew.get("seats", []) if x["position"] == pos and x["role"] == "observer"), None)
        if seat is None and crew.get("access") != "instructor":
            raise SeatHttpError(403, "not-observer", "Only an observer of {position} comments on it",
                                position=pos[:40])
        s = hub.session()
        mine = [c for c in s.comments.values() if c.get("by") == ident.person_id]
        if len(mine) >= C.MAX_COMMENTS_PER_PERSON:
            raise SeatHttpError(413, "full", "You have reached the comment limit for this session")
        ctx = hub.context()
        try:
            rec = C.new_comment(by=ident.person_id, name=ident.name, team=crew.get("team"),
                                observed_team=(seat or {}).get("team"), position=pos,
                                tag=str(b.get("tag") or ""), happened=b.get("happened"),
                                did=b.get("did"), effect=b.get("effect"), wall=hub.wall(),
                                sim=float(hub.sim_clock()), card=ctx.get("card"), phase=ctx.get("phase"))
        except ValueError as e:
            raise SeatHttpError(400, str(e), {"tag": "Choose one of the five tags",
                                              "happened": "Write what happened"}[str(e)]) from None
        hub.sessions.record(s, rec)
        return ok({"status": "ok", "comment": public_comment(rec, mine=True)})

    @guard
    async def delete_comment(request):
        b = await body_of(request)
        ident, _crew = await who(request)
        if ident is None:
            raise SeatHttpError(409, "seats-off", "Comments need console seats")
        s = hub.session()
        c = s.comments.get(str(b.get("id") or ""))
        if c is None or c.get("by") != ident.person_id:
            raise SeatHttpError(404, "no-comment", "No such comment of yours")
        hub.sessions.record(s, {"t": "comment_del", "id": c["id"], "by": ident.person_id,
                                "at": C._iso(hub.wall())})
        return ok({"status": "ok"})

    @guard
    async def release(request):
        b = await body_of(request)
        ins = await need_instructor(request)
        team = str(b.get("team") or "")
        if team not in C.TEAMS:
            raise SeatHttpError(400, "team", "Team must be garnet or grey")
        s = hub.session()
        hub.sessions.record(s, {"t": "release", "team": team, "on": bool(b.get("on", True)),
                                "at": C._iso(hub.wall()), "by": ins.name})
        return ok({"status": "ok", "released": dict(s.released)})

    # ── exports ──
    def lang_of(request) -> str:
        lg = (request.query.get("lang") or "en")[:2].lower()
        return lg if lg in ("en", "fr") else "en"

    async def subject(request):
        """(ident, crew, person id) the export is about: yourself, or for an instructor
        ?person=<account>."""
        ident, crew = await who(request)
        if ident is None:
            raise SeatHttpError(409, "seats-off", "Exports need console seats (SMO_SEATS=iap or local)")
        target = (request.query.get("person") or "").strip().lower()
        if target and target != ident.person_id:
            if not ident.instructor:
                raise SeatHttpError(403, "instructor", "Only an instructor may do this")
            p = svc.registry.persons.get(target)
            name = p.display_name if p else target
            return target, name, hub.crew_for(target, instructor=False)
        return ident.person_id, ident.name, crew

    def respond(doc: dict, fmt: str, lang: str, kind: str) -> web.Response:
        fname = X.file_name(doc, kind, lang)
        if fmt == "json":
            return web.Response(text=json.dumps(doc, ensure_ascii=False, indent=1),
                                content_type="application/json",
                                headers={**_NO_STORE, "Content-Disposition": f'attachment; filename="{fname}.json"'})
        if fmt == "csv":
            return web.Response(text=X.to_csv(doc, kind, lang), content_type="text/csv",
                                charset="utf-8",
                                headers={**_NO_STORE, "Content-Disposition": f'attachment; filename="{fname}.csv"'})
        html = X.observation_html(doc, lang) if kind == "observation" else X.console_html(doc, lang)
        return web.Response(text=html, content_type="text/html", charset="utf-8", headers=_NO_STORE)

    @guard
    async def export_observation(request):
        pid, name, crew = await subject(request)
        s = hub.session()
        rows = [c for c in s.comments.values() if c.get("by") == pid]
        doc = X.observation_doc(hub, s, pid=pid, name=name, crew=crew, comments=rows)
        return respond(doc, request.query.get("format", "html"), lang_of(request), "observation")

    @guard
    async def export_console(request):
        pid, name, crew = await subject(request)
        s = hub.session()
        doc = X.console_doc(hub, s, pid=pid, name=name, crew=crew,
                            logbook=_logbook_entries(request.app, pid, s))
        return respond(doc, request.query.get("format", "html"), lang_of(request), "console")

    r = app.router
    r.add_get("/api/seats/crew", get_crew)
    r.add_post("/api/seats/crew/console", set_console)
    r.add_post("/api/seats/crew/policy", set_policy)
    r.add_post("/api/seats/crew/pause", set_pause)
    r.add_post("/api/seats/crew/mark", mark)
    r.add_post("/api/seats/preparing", preparing)
    r.add_get("/api/seats/comments", get_comments)
    r.add_post("/api/seats/comments", post_comment)
    r.add_post("/api/seats/comments/delete", delete_comment)
    r.add_post("/api/seats/comments/release", release)
    r.add_get("/api/seats/export/observation", export_observation)
    r.add_get("/api/seats/export/console", export_console)

    async def _purge_loop(app_):
        while True:
            try:
                n = await asyncio.to_thread(hub.sessions.purge)
                if n:
                    logger.info("ops sessions: %d deleted after their date", n)
            except Exception:  # noqa: BLE001
                logger.exception("ops sessions purge failed")
            await asyncio.sleep(3600)

    key = web.AppKey("crew_purge", asyncio.Task)

    async def _start(app_):
        app_[key] = asyncio.create_task(_purge_loop(app_))

    async def _stop(app_):
        t = app_.get(key)
        if t:
            t.cancel()

    try:
        app.on_startup.append(_start)
        app.on_cleanup.append(_stop)
    except RuntimeError:          # a frozen app (tests that mount late): no purge task
        pass


async def _maybe_await(v):
    if asyncio.iscoroutine(v):
        await v


def _logbook_entries(app: web.Application, pid: str, s: C.Session) -> list[dict]:
    """The person's own decisions and notes from their private logbook, during the session."""
    try:
        from smo_common.logbook.aiohttp_routes import STORE_KEY
        store = app.get(STORE_KEY)
        if store is None:
            return []
        start = C._parse(s.meta.get("created"))
        out = []
        for e in store.entries(pid):
            if e.get("kind") not in ("decision", "thought", "observation"):
                continue
            ts = C._parse(e.get("ts"))
            if start is not None and ts is not None and ts < start:
                continue
            out.append({"ts": e.get("ts"), "sim_ts": e.get("sim_ts"), "kind": e.get("kind"),
                        "text": e.get("text"), "tool": e.get("tool"),
                        "record": e.get("record")})
        return sorted(out, key=lambda e: e.get("ts") or "")
    except Exception as e:  # noqa: BLE001
        logger.debug("console export: logbook unreadable: %s", e)
        return []


# ════════════════════════════════════════════════════ the gate ═══

#: Read-only POSTs everyone who may watch may make.
_READ_POSTS = ("/api/displays/alarm-trends", "/api/reports/validate", "/api/reports/generate")
#: Always open (identity, the seat board, comments and exports, voice, the private logbook).
_OPEN = ("/api/seats", "/api/logbook", "/api/voice/", "/api/positions", "/api/client-config",
         "/static/", "/voice", "/seats", "/favicon")


def crew_gate(svc) -> Callable:
    """aiohttp middleware: outside a person's slot, the MCS shows only what is allowed;
    people who may only watch (observers, viewers) cannot change anything on the server."""

    @web.middleware
    async def gate(request, handler):
        hub = svc.crew
        if not svc.enforced or hub is None or not hub.active:
            return await handler(request)
        path = request.path
        if path.startswith(_OPEN) or path in ("/healthz",):
            return await handler(request)
        try:
            ident = await svc.identify(request)
        except Exception:  # noqa: BLE001 -- 401 is answered by the routes themselves
            return await handler(request)
        if ident is None or not ident.name or ident.instructor:
            return await handler(request)
        crew = hub.crew_for(ident.person_id, instructor=False)
        access = crew.get("access")
        if access == "none":
            if path.startswith("/api/") or path == "/ws":
                return web.json_response({"status": "denied", "code": "not-in-slot",
                                          "error": "Not your session: the console opens in your slot",
                                          "next": crew.get("next")}, status=403, headers=_NO_STORE)
            from .crew_export import gate_page
            return web.Response(text=gate_page(crew, request), content_type="text/html",
                                status=403, headers=_NO_STORE)
        if request.method in ("POST", "PUT", "DELETE", "PATCH") and path.startswith("/api/") \
                and path not in _READ_POSTS:
            if not svc.registry.operate_positions(ident.person_id):
                code = "observer" if any(s["role"] == "observer" for s in crew.get("seats", [])) \
                    else "read-only"
                return web.json_response(
                    {"status": "denied", "code": code,
                     "error": "Observers watch and comment; they cannot command or change anything"
                     if code == "observer" else "You may watch this session; you cannot change anything"},
                    status=403, headers=_NO_STORE)
        return await handler(request)

    return gate
