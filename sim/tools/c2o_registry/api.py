"""The registry's HTTP API on the welcome page (CLASS_REGISTRY.md §4).

``register(app, ...)`` adds every ``/api/registry/*`` route and the admin pages to the portal's
aiohttp application. Identity comes from IAP (signed header when its audience is configured);
the instructor rule is the welcome page's (``SMO_INSTRUCTORS``).
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
import os
import secrets
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

from aiohttp import web

from . import access, batches, catalog, classlist, controller, model, timetable, tz, usernames
from .store import Conflict, Store, acct_ref

logger = logging.getLogger("c2o_registry")

IAP_USER_HEADER = "X-Goog-Authenticated-User-Email"
IAP_JWT_HEADER = "X-Goog-IAP-JWT-Assertion"
CSRF_HEADER = "X-C2O-CSRF"
SCHEDULE_YAML = Path(__file__).resolve().parents[3] / "design" / "docs" / "orbit_north" / "winter2027" / "schedule.yaml"
REG_KEY = web.AppKey("c2o_registry", object)


@dataclass
class Ident:
    """Who is asking. ``instructor`` is the owner's rule (SMO_INSTRUCTORS: every route, accounts
    included); ``staff`` maps the classes whose teaching team lists the account to its role there
    (``instructor`` or ``ta``: the session routes of that class, no accounts)."""
    account: str | None
    instructor: bool
    verified: bool
    cloud: bool
    staff: dict = field(default_factory=dict)

    def teaches(self, cid: str | None) -> bool:
        return self.instructor or (cid is not None and cid in self.staff)


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, **extra):
        super().__init__(message)
        self.status, self.code, self.extra = status, code, extra


def _err(status: int, code: str, message: str, **extra) -> web.Response:
    return web.json_response({"error": code, "message": message, **extra}, status=status,
                             headers={"Cache-Control": "no-store"})


class Registry:
    """Shared state of the routes: the store, identity, clock and the probes."""

    def __init__(self, store: Store, *, domain: str, link_state=None, verifier=None, clock=None,
                 extra_instructors: frozenset = frozenset(), csrf_secret: bytes | None = None,
                 batch_key: bytes | None = None, schedule_path: Path | None = None, env=None):
        self.store = store
        self.domain = domain
        self.cloud = bool(domain)
        self.link_state = link_state          # async () -> "UP" | "DOWN" | ...
        self.verifier = verifier              # smo_common IapVerifier or None
        self._clock = clock
        self.extra_instructors = extra_instructors
        self.csrf_secret = csrf_secret or secrets.token_bytes(32)
        self.batch_key = batch_key
        self.schedule_path = schedule_path or SCHEDULE_YAML
        self.env = os.environ if env is None else env
        self.agent = None                     # the registry agent (agent.Agent) when it may drive the simulator

    # ── identity ───────────────────────────────────────────────────
    def now(self) -> datetime:
        if self._clock is not None:
            return self._clock()
        fixed = self.env.get("SMO_REGISTRY_NOW", "").strip()
        return tz.parse(fixed) if fixed else tz.now_utc()

    def instructor_list(self) -> frozenset:
        from smo_common.web.identity import instructor_emails
        return instructor_emails(self.env) | self.extra_instructors

    async def ident(self, request) -> Ident:
        raw = (request.headers.get(IAP_USER_HEADER) or "").strip()
        plain = (raw.split(":", 1)[1] if ":" in raw else raw).strip().lower()[:254] or None
        account, verified = plain, False
        if self.verifier is not None and self.verifier.audiences:
            token = request.headers.get(IAP_JWT_HEADER) or ""
            try:
                claims = await self.verifier.verify(token)
            except Exception as e:  # noqa: BLE001 -- IapJwtError or key trouble
                raise ApiError(403, "sign-in-unverified", "Your sign-in could not be verified. Reload the page.",
                               reason=getattr(e, "code", "error"))
            account, verified = claims["email"], True
            if plain and plain != account:
                raise ApiError(403, "sign-in-mismatch", "The sign-in headers disagree.")
        listed = self.instructor_list()
        if account is None and not listed and not self.cloud:
            instructor = True                 # laptop: the person at the keyboard
        else:
            instructor = account is not None and account in listed
        staff = {}
        if account:
            staff = access.teaching({"classes": self.store.classes()}, account)
        return Ident(account, instructor, verified, self.cloud, staff)

    def csrf_token(self, ident: Ident) -> str:
        mac = hmac.new(self.csrf_secret, (ident.account or "local").encode(), hashlib.sha256).digest()
        return base64.urlsafe_b64encode(mac[:24]).decode()

    def check_write(self, request, ident: Ident) -> None:
        if self.store.read_only:
            raise ApiError(409, "fixture-read-only", "This server reads the shared fixture; writes are refused.")
        if self.cloud and not ident.verified:
            raise ApiError(403, "audience-unset", "Changes need a verified sign-in: rerun setup.sh, then "
                                                  "vm-bootstrap.sh refresh on the ground VM (README, Class registry).")
        tok = request.headers.get(CSRF_HEADER) or ""
        if not hmac.compare_digest(tok, self.csrf_token(ident)):
            raise ApiError(403, "csrf", "This page is out of date. Reload it and try again.")
        origin = request.headers.get("Origin")
        if origin and self.cloud and origin.rstrip("/") != f"https://app.{self.domain}":
            raise ApiError(403, "origin", "Requests from other sites are refused.")
        ctype = (request.content_type or "").lower()
        if request.can_read_body and ctype not in ("application/json", "multipart/form-data"):
            raise ApiError(415, "content-type", "Send JSON or a file upload.")

    async def link_up(self) -> bool:
        if self.link_state is None:
            return False
        try:
            return (await self.link_state()) in ("UP", "DEGRADED", "DIRECT")
        except Exception:  # noqa: BLE001
            return False

    def snapshot(self) -> dict:
        return self.store.snapshot()


def _if_match(request) -> int | None:
    v = (request.headers.get("If-Match") or "").strip().strip('"').strip("W/").strip('"')
    if not v:
        return None
    try:
        return int(v)
    except ValueError:
        raise ApiError(400, "bad-if-match", "If-Match must be a revision number") from None


def _etag(rev) -> dict:
    return {"ETag": f'"{int(rev or 0)}"', "Cache-Control": "no-store"}


async def _body(request) -> dict:
    try:
        b = await request.json()
    except (ValueError, UnicodeDecodeError):
        raise ApiError(400, "bad-json", "The body must be JSON.") from None
    if not isinstance(b, dict):
        raise ApiError(400, "bad-json", "The body must be a JSON object.")
    return b


def register(app: web.Application, reg: Registry) -> None:
    app[REG_KEY] = reg
    store = reg.store

    def handler(fn, *, write=False, instructor=False, teach=False):
        """``instructor``: the owner's routes (SMO_INSTRUCTORS). ``teach``: also the teaching team
        of the class named in the path (any class's teaching team when the path names none)."""
        async def h(request):
            try:
                ident = await reg.ident(request)
                if instructor and not ident.instructor:
                    raise ApiError(403, "instructors-only", "This is for the instructors.")
                if teach and not ident.instructor:
                    cid = request.match_info.get("cls")
                    if not (ident.staff and (cid is None or cid in ident.staff)):
                        raise ApiError(403, "instructors-only", "This is for the class's teaching team.")
                if write:
                    reg.check_write(request, ident)
                return await fn(request, ident)
            except ApiError as e:
                return _err(e.status, e.code, str(e), **e.extra)
            except Conflict as e:
                st = 404 if e.code == "not-found" else (400 if e.code.startswith("bad") else 409)
                return _err(st, e.code, str(e), **({"rev": e.rev} if e.rev is not None else {}))
            except (model.Invalid, timetable.SlotError, classlist.ListError) as e:
                return _err(400, getattr(e, "code", "invalid"), str(e))
        return h

    def get_cls(cid: str, ident: Ident) -> tuple[dict, dict | None]:
        cls = store.get_class(cid)
        if cls is None:
            raise ApiError(404, "not-found", "No such class.")
        me = model.by_account(cls, ident.account or "") if ident.account else None
        if not ident.teaches(cid) and (me is None or me.get("status") != "active"):
            raise ApiError(404, "not-found", "No such class.")
        return cls, me

    # ── everyone ─────────────────────────────────────────────────────
    async def r_me(request, ident):
        return web.json_response(access.me(reg.snapshot(), ident.account, instructor=ident.instructor),
                                 headers={"Cache-Control": "no-store"})

    async def r_class(request, ident):
        cls, me = get_cls(request.match_info["cls"], ident)
        if ident.instructor:
            body = model.for_instructor(cls)
        elif ident.teaches(cls["id"]):
            body = model.for_staff(cls)
        else:
            body = model.for_member(cls, me["id"])
        return web.json_response(body, headers=_etag(cls.get("rev")))

    async def r_design_get(request, ident):
        cls, _ = get_cls(request.match_info["cls"], ident)
        return web.json_response((cls.get("design") or {}).get("roles") or {}, headers=_etag(cls.get("rev")))

    async def r_ops_get(request, ident):
        cls, _ = get_cls(request.match_info["cls"], ident)
        return web.json_response(cls.get("ops") or {}, headers=_etag(cls.get("rev")))

    async def r_teams_get(request, ident):
        cls, _ = get_cls(request.match_info["cls"], ident)
        return web.json_response({t: v.get("members", []) for t, v in (cls.get("teams") or {}).items()},
                                 headers=_etag(cls.get("rev")))

    def _range(q) -> tuple[datetime | None, datetime | None]:
        out = []
        for k in ("from", "to"):
            v = (q.get(k) or "").strip()
            if not v:
                out.append(None)
                continue
            try:
                if len(v) == 10:
                    d = date.fromisoformat(v)
                    out.append(tz.local(d if k == "from" else d + timedelta(days=1), "00:00",
                                        tz.zone(store.timetable().get("time_zone"))))
                else:
                    out.append(tz.parse(v))
            except ValueError:
                raise ApiError(400, "bad-range", f"{k}: a date (YYYY-MM-DD) or an ISO time") from None
        return out[0], out[1]

    async def r_timetable(request, ident):
        snap = reg.snapshot()
        a, b = _range(request.query)
        ps = access.visible_slots(snap, ident.account, instructor=ident.instructor)
        at = reg.now()
        t = snap["timetable"]
        return web.json_response({"time_zone": t.get("time_zone"), "rev": t.get("rev", 0),
                                  "slots": [timetable.view(p, at, staff=ident.teaches(p.slot["class"]))
                                            for p in timetable.in_range(ps, a, b)]},
                                 headers=_etag(t.get("rev")))

    async def r_now(request, ident):
        snap = reg.snapshot()
        return web.json_response(access.now(snap, ident.account, instructor=ident.instructor, at=reg.now(),
                                            link_up=await reg.link_up(), control=store.merged_control()),
                                 headers={"Cache-Control": "no-store"})

    async def r_catalog(request, ident):
        return web.json_response({
            "positions": [{"id": k, "en": v[0], "fr": v[1]} for k, v in catalog.POSITIONS.items()],
            "teams": [{"id": k, "en": v[0], "fr": v[1]} for k, v in catalog.TEAMS.items()],
            "design_roles": [{"id": k, "en": v[0], "fr": v[1]} for k, v in catalog.DESIGN_ROLES.items()],
            "presets": {p: catalog.roles_for(p) for p in catalog.DESIGN_PRESETS},
            "optional_roles": list(catalog.OPTIONAL_ROLES),
            "sim_configs": catalog.sim_configs(),
            "start_points": catalog.known_breakpoints(None if store.read_only else store.root),
        }, headers={"Cache-Control": "no-store"})

    async def r_csrf(request, ident):
        return web.json_response({"token": reg.csrf_token(ident)}, headers={"Cache-Control": "no-store"})

    # ── instructors: classes, roles, teams, missions ───────────────
    def _update(request, ident, action, fn, **kw):
        cid = request.match_info["cls"]
        cls, res = store.update_class(cid, fn, by=ident.account, action=action, if_rev=_if_match(request), **kw)
        return cls, res

    async def r_design_put(request, ident):
        body = await _body(request)
        cls, res = _update(request, ident, "design.set", lambda c: model.set_design(c, body))
        return web.json_response(res, headers=_etag(cls["rev"]))

    async def r_ops_put(request, ident):
        body = await _body(request)
        cls, res = _update(request, ident, "ops.set", lambda c: model.set_ops(c, body))
        return web.json_response(res, headers=_etag(cls["rev"]))

    async def r_teams_put(request, ident):
        body = await _body(request)
        cls, res = _update(request, ident, "teams.set", lambda c: model.set_teams(c, body))
        return web.json_response(res, headers=_etag(cls["rev"]))

    async def r_missions_put(request, ident):
        body = await _body(request)
        cls, res = _update(request, ident, "missions.set", lambda c: model.set_missions(c, body))
        return web.json_response({"missions": cls["missions"], "access": cls["access"]}, headers=_etag(cls["rev"]))

    async def r_classes(request, ident):
        out = []
        acc = store.accounts()
        for c in store.classes().values():
            people = c.get("people") or []
            out.append({"id": c["id"], "title": c["title"], "state": c.get("state"), "term": c.get("term"),
                        "people": len([p for p in people if p.get("status") == "active"]),
                        "accounts": {s: sum(1 for p in people if p.get("account_state") == s) for s in model.ACCOUNT_STATES},
                        "rev": c.get("rev", 0)})
        return web.json_response({"classes": out, "accounts_read_at": acc.get("read_at")},
                                 headers={"Cache-Control": "no-store"})

    async def r_class_create(request, ident):
        b = await _body(request)
        cls = model.new_class(b.get("id", ""), b.get("title_en") or (b.get("title") or {}).get("en", ""),
                              b.get("title_fr") or (b.get("title") or {}).get("fr", ""),
                              starts=b.get("starts", ""), ends=b.get("ends", ""))
        cls = store.create_class(cls, ident.account)
        return web.json_response(model.for_instructor(cls), status=201, headers=_etag(cls["rev"]))

    async def r_class_state(request, ident):
        b = await _body(request)
        st = b.get("state")
        if st not in ("active", "archived"):
            raise ApiError(400, "bad-state", "state is active or archived")

        def fn(c):
            c["state"] = st
        cls, _ = _update(request, ident, "class.state", fn, detail={"state": st})
        return web.json_response({"state": cls["state"]}, headers=_etag(cls["rev"]))

    # ── instructors: people ────────────────────────────────────────
    async def r_people(request, ident):
        cid = request.match_info["cls"]
        store.sync_accounts()
        cls = store.get_class(cid)
        if cls is None:
            raise ApiError(404, "not-found", "No such class.")
        return web.json_response({"people": cls.get("people") or [], "rev": cls.get("rev", 0)},
                                 headers=_etag(cls.get("rev")))

    def _taken(exclude_cls: str | None = None) -> set[str]:
        taken = set(store.accounts().get("accounts", {}).keys())
        for c in store.classes().values():
            taken |= {p.get("account", "") for p in c.get("people") or []}
        return {t.lower() for t in taken if t}

    async def r_person_add(request, ident):
        b = await _body(request)
        taken = _taken()
        cls, p = _update(request, ident, "people.add", lambda c: model.add_person(c, b, domain=reg.domain or store.domain,
                                                                                  taken=taken))
        return web.json_response(p, status=201, headers=_etag(cls["rev"]))

    async def r_person_edit(request, ident):
        b = await _body(request)
        pid = request.match_info["pid"]
        cls, p = _update(request, ident, "people.edit",
                         lambda c: model.edit_person(c, pid, b, domain=reg.domain or store.domain), target=[pid])
        return web.json_response(p, headers=_etag(cls["rev"]))

    async def r_person_del(request, ident):
        pid = request.match_info["pid"]
        cls, p = _update(request, ident, "people.remove", lambda c: model.remove_person(c, pid), target=[pid])
        return web.json_response({"removed": pid, "account": p.get("account"),
                                  "account_state": p.get("account_state")}, headers=_etag(cls["rev"]))

    async def r_import(request, ident):
        cid = request.match_info["cls"]
        cls = store.get_class(cid)
        if cls is None:
            raise ApiError(404, "not-found", "No such class.")
        if not (request.content_type or "").startswith("multipart/"):
            raise ApiError(400, "no-file", "Send the class list as a file upload (field 'file').")
        form = await request.post()
        f = form.get("file")
        if f is None or not hasattr(f, "file"):
            raise ApiError(400, "no-file", "No file in the upload.")
        data = f.file.read(classlist.MAX_BYTES + 1)
        rows = classlist.read(data, getattr(f, "filename", "") or "")
        del data
        accounts = {}
        skip = set()
        try:
            accounts = {int(k): str(v) for k, v in json.loads(form.get("accounts") or "{}").items()}
            skip = {int(x) for x in json.loads(form.get("skip") or "[]")}
        except (ValueError, TypeError):
            raise ApiError(400, "bad-form", "accounts and skip must be JSON") from None
        plan = classlist.preview(rows, cls, taken=_taken(), domain=reg.domain or store.domain, accounts=accounts)
        acc = store.accounts()
        used = len(acc.get("accounts") or {}) if acc.get("read_at") else None
        adding = [r for r in plan["rows"] if r["status"] in ("new", "check") and r.get("account") and r["row"] not in skip]
        cap = int(reg.env.get("SMO_REGISTRY_USER_CAP", "50") or 50)
        seats = {"cap": cap, "used": used, "adding": len(adding),
                 "after": (used + len(adding)) if used is not None else None}
        if request.query.get("apply") != "1":
            return web.json_response({"dry_run": True, **plan, "seats": seats}, headers={"Cache-Control": "no-store"})

        def fn(c):
            added = []
            for r in adding:
                c["people"].append({"id": usernames.person_id(r["account"]), "given": r["given"], "family": r["family"],
                                    "lang": r["lang"], "level": r["level"], "contact": r["contact"],
                                    "account": r["account"], "status": "active", "account_state": "none",
                                    "twosv": None})
                added.append(usernames.person_id(r["account"]))
            # everyone new is a customer, like the rest of the class in week 2
            roles = c["design"].setdefault("roles", {})
            if "customer" in roles and request.query.get("customer", "1") == "1":
                roles["customer"] = roles["customer"] + [a for a in added if a not in roles["customer"]]
            return added
        cls2, added = store.update_class(cid, fn, by=ident.account, action="people.import", if_rev=_if_match(request),
                                         detail={"added": len(adding), "skipped": len(plan["rows"]) - len(adding)})
        return web.json_response({"dry_run": False, "added": added, **plan, "seats": seats}, headers=_etag(cls2["rev"]))

    # ── instructors: accounts ───────────────────────────────────────
    async def r_batch_new(request, ident):
        cid = request.match_info["cls"]
        b = await _body(request)
        store.sync_accounts()
        cls = store.get_class(cid)
        if cls is None:
            raise ApiError(404, "not-found", "No such class.")
        want = b.get("people")
        people = [p for p in cls.get("people") or [] if p.get("status") == "active"
                  and p.get("account_state") in ("none", "error", "missing")
                  and (want is None or p["id"] in want)]
        if not people:
            raise ApiError(409, "nothing-to-do", "Everyone chosen already has an account or is in a batch.")
        acc = store.accounts()
        cap = int(reg.env.get("SMO_REGISTRY_USER_CAP", "50") or 50)
        if acc.get("read_at") and len(acc.get("accounts") or {}) + len(people) > cap:
            if not b.get("over_cap"):
                raise ApiError(409, "over-cap", f"That makes {len(acc['accounts']) + len(people)} accounts; "
                                                f"Cloud Identity Free allows {cap}.",
                               used=len(acc["accounts"]), adding=len(people), cap=cap)
        batch = batches.sign(batches.build(cls, people, domain=reg.domain or store.domain,
                                           made_by=acct_ref(ident.account), now=reg.now()), reg.batch_key)
        store.put_batch(batch, ident.account)
        ids = {p["id"] for p in people}

        def fn(c):
            for p in c["people"]:
                if p["id"] in ids:
                    p["account_state"] = "prepared"
            return sorted(ids)
        store.update_class(cid, fn, by=ident.account, action="accounts.prepared")
        return web.json_response(batch, status=201, headers={
            "Cache-Control": "no-store", "Content-Disposition": f'attachment; filename="c2o-{batch["id"]}.json"'})

    async def r_batch_get(request, ident):
        b = store.batch(request.match_info["bid"])
        if b is None:
            raise ApiError(404, "not-found", "No such batch.")
        return web.json_response(b, headers={"Cache-Control": "no-store",
                                             "Content-Disposition": f'attachment; filename="c2o-{b["id"]}.json"'})

    async def r_accounts(request, ident):
        store.sync_accounts()
        acc = store.accounts()
        a = acc.get("accounts") or {}
        cap = int(acc.get("cap") or reg.env.get("SMO_REGISTRY_USER_CAP", "50") or 50)
        return web.json_response({
            "read_at": acc.get("read_at"), "cap": cap, "count": len(a) if acc.get("read_at") else None,
            "suspended": sum(1 for v in a.values() if v.get("suspended")),
            "twosv_enrolled": sum(1 for v in a.values() if v.get("twosv")),
            "batches": [{"id": b["id"], "class": b.get("class"), "made_at": b.get("made_at"),
                         "count": len(b.get("accounts") or []), "signed": str(b.get("sig", "")).startswith("hmac")}
                        for b in store.batches()[:20]],
        }, headers={"Cache-Control": "no-store"})

    # ── instructors: timetable ──────────────────────────────────────
    async def r_tt_put(request, ident):
        b = await _body(request)
        slots = b.get("slots")
        if not isinstance(slots, list):
            raise ApiError(400, "bad-body", "slots: a list")
        t = store.set_slots(slots, by=ident.account, action="timetable.set", if_rev=_if_match(request),
                            detail={"slots": len(slots)})
        return web.json_response({"rev": t["rev"], "slots": len(t["slots"])}, headers=_etag(t["rev"]))

    async def r_slot_add(request, ident):
        b = await _body(request)
        cur = store.timetable()["slots"]
        if any(s["id"] == b.get("id") for s in cur):
            raise ApiError(409, "exists", "A slot with that id exists.")
        t = store.set_slots(cur + [b], by=ident.account, action="timetable.add", if_rev=_if_match(request),
                            detail={"slot": b.get("id")})
        return web.json_response(next(s for s in t["slots"] if s["id"] == str(b.get("id", "")).lower()),
                                 status=201, headers=_etag(t["rev"]))

    async def r_slot_put(request, ident):
        b = await _body(request)
        sid = request.match_info["sid"]
        cur = store.timetable()["slots"]
        if not any(s["id"] == sid for s in cur):
            raise ApiError(404, "not-found", "No such slot.")
        b["id"] = b.get("id") or sid
        new = [b if s["id"] == sid else s for s in cur]
        t = store.set_slots(new, by=ident.account, action="timetable.edit", if_rev=_if_match(request),
                            detail={"slot": sid})
        return web.json_response(next(s for s in t["slots"] if s["id"] == b["id"].lower()), headers=_etag(t["rev"]))

    async def r_slot_del(request, ident):
        sid = request.match_info["sid"]
        cur = store.timetable()["slots"]
        if not any(s["id"] == sid for s in cur):
            raise ApiError(404, "not-found", "No such slot.")
        t = store.set_slots([s for s in cur if s["id"] != sid], by=ident.account, action="timetable.remove",
                            if_rev=_if_match(request), detail={"slot": sid})
        return web.json_response({"removed": sid}, headers=_etag(t["rev"]))

    async def r_tt_copy(request, ident):
        b = await _body(request)
        cur = store.timetable()["slots"]
        try:
            if b.get("slot"):
                src = next((s for s in cur if s["id"] == b["slot"]), None)
                if src is None:
                    raise ApiError(404, "not-found", "No such slot.")
                taken = {s["id"] for s in cur}
                start = date.fromisoformat(src["date"])
                dates = [date.fromisoformat(d) for d in b.get("dates") or []]
                dates += [start + timedelta(weeks=int(n)) for n in b.get("weeks") or []]
                new = [timetable.copy_slot(src, d, taken) for d in dates]
            else:
                new = timetable.copy_week(cur, date.fromisoformat(b.get("week_of", "")),
                                          [date.fromisoformat(d) for d in b.get("to") or []])
        except (TypeError, ValueError):
            raise ApiError(400, "bad-body", "slot with dates or weeks, or week_of with to: dates YYYY-MM-DD") from None
        if not new:
            raise ApiError(400, "nothing-to-do", "Nothing to copy.")
        t = store.set_slots(cur + new, by=ident.account, action="timetable.copy", if_rev=_if_match(request),
                            detail={"added": [s["id"] for s in new]})
        return web.json_response({"added": [s["id"] for s in new], "rev": t["rev"]}, headers=_etag(t["rev"]))

    async def r_tt_import(request, ident):
        import yaml
        try:
            doc = yaml.safe_load(reg.schedule_path.read_text(encoding="utf-8"))
        except OSError:
            raise ApiError(404, "no-schedule", "WP1's schedule.yaml is not on this server yet.") from None
        b = await _body(request) if request.can_read_body else {}
        cid = b.get("class") or (doc.get("course") or {}).get("class_id")
        if store.get_class(cid) is None:
            raise ApiError(409, "no-class", f"Create the class {cid!r} first (or name another class).", class_id=cid)
        new = timetable.from_schedule(doc, cid)
        cur = store.timetable()["slots"]
        ids_new = {s["id"] for s in new}
        keep = [s for s in cur if s["id"] not in ids_new]
        replaced = sorted(ids_new & {s["id"] for s in cur})
        if request.query.get("apply") != "1":
            zone = tz.zone(store.timetable().get("time_zone"))
            try:
                checked = timetable.check_all(keep + new, zone, classes=store.classes())
            except timetable.SlotError as e:
                raise ApiError(409, e.code, str(e)) from None
            return web.json_response({"dry_run": True, "class": cid, "slots": [s for s in checked if s["id"] in ids_new],
                                      "replaces": replaced, "keeps": len(keep)}, headers={"Cache-Control": "no-store"})
        t = store.set_slots(keep + new, by=ident.account, action="timetable.import", if_rev=_if_match(request),
                            detail={"from": "schedule.yaml", "slots": len(new), "replaced": len(replaced)})
        return web.json_response({"dry_run": False, "rev": t["rev"], "imported": len(new), "replaced": replaced},
                                 headers=_etag(t["rev"]))

    # ── instructors: platform (controller) ──────────────────────────
    async def r_platform(request, ident):
        snap = reg.snapshot()
        zone = tz.zone(snap["time_zone"])
        ps = timetable.placed(snap["timetable"].get("slots") or [], zone)
        at = reg.now()
        ctl = store.merged_control()
        p = controller.plan(ps, at, ctl)
        status = store.controller_status()
        return web.json_response({
            "at": tz.utc_iso(at), "control": {k: v for k, v in ctl.items() if k not in ("c2o_registry", "kind")},
            "wanted": {k: "on" if v else "off" for k, v in p["wanted"].items()},
            "next_change": ({"at": tz.utc_iso(p["next_change"]["at"]),
                             "wanted": {k: "on" if v else "off" for k, v in p["next_change"]["wanted"].items()}}
                            if p["next_change"] else None),
            "ground_off_at": tz.utc_iso(p["ground_off_at"]) if p["ground_off_at"] else None,
            "next_on_at": tz.utc_iso(p["next_on_at"]) if p["next_on_at"] else None,
            "controller": status, "link_up": await reg.link_up(),
            "cost": controller.cost_estimate(ps),
        }, headers={"Cache-Control": "no-store"})

    async def r_extend(request, ident):
        b = await _body(request)
        try:
            minutes = int(b.get("minutes", 30))
        except (TypeError, ValueError):
            raise ApiError(400, "bad-minutes", "minutes: a number") from None
        if not 5 <= minutes <= 120:
            raise ApiError(400, "bad-minutes", "between 5 and 120 minutes")
        snap = reg.snapshot()
        ps = timetable.placed(snap["timetable"].get("slots") or [], tz.zone(snap["time_zone"]))
        at = reg.now()
        ctl = store.control()
        p = controller.plan(ps, at, store.merged_control())
        base = max([x for x in (p["ground_off_at"], at) if x is not None])
        cur = controller._until(ctl.get("extend"))
        if cur and cur > base:
            base = cur
        until = base + timedelta(minutes=minutes)
        vms = [vm for vm, on in p["wanted"].items() if on] or ["ground"]
        ctl["extend"] = {"until": tz.utc_iso(until), "vms": vms, "by": acct_ref(ident.account)}
        store.set_control(ctl, by=ident.account, action="platform.extend")
        return web.json_response({"extend": ctl["extend"]}, headers={"Cache-Control": "no-store"})

    async def r_session(request, ident):
        b = await _body(request)
        ctl = store.control()
        ctl["session"] = {"running": bool(b.get("running")), "at": tz.utc_iso(reg.now()), "by": acct_ref(ident.account)}
        store.set_control(ctl, by=ident.account, action="platform.session")
        return web.json_response({"session": ctl["session"]}, headers={"Cache-Control": "no-store"})

    async def r_staged_get(request, ident):
        cls, _ = get_cls(request.match_info["cls"], ident)
        if not ident.teaches(cls["id"]):
            raise ApiError(403, "instructors-only", "This is for the instructors.")
        return web.json_response(cls.get("staged") or {}, headers=_etag(cls.get("rev")))

    async def r_staged_put(request, ident):
        body = await _body(request)
        name = request.match_info["name"]
        cls, res = _update(request, ident, "staged.set", lambda c: model.stage(c, name, body), detail={"set": name})
        return web.json_response(res, headers=_etag(cls["rev"]))

    async def r_staged_del(request, ident):
        name = request.match_info["name"]

        def fn(c):
            if name not in (c.get("staged") or {}):
                raise model.Invalid("not-found", "no such prepared set")
            del c["staged"][name]
        cls, _ = _update(request, ident, "staged.remove", fn, detail={"set": name})
        return web.json_response({"removed": name}, headers=_etag(cls["rev"]))

    async def r_staged_apply(request, ident):
        name = request.match_info["name"]
        cls, _ = _update(request, ident, "staged.apply", lambda c: model.apply_stage(c, name), detail={"set": name})
        return web.json_response({"applied": name, "design": cls["design"]["roles"], "ops": cls["ops"],
                                  "teams": {t: v["members"] for t, v in cls["teams"].items()}}, headers=_etag(cls["rev"]))

    async def r_audit(request, ident):
        return web.json_response({"audit": store.audit_tail(200)}, headers={"Cache-Control": "no-store"})

    # ── the owner: teaching team; everyone teaching: the class's settings ──
    async def r_staff_put(request, ident):
        body = await _body(request)
        cls, res = _update(request, ident, "staff.set",
                           lambda c: model.set_staff(c, body, domain=reg.domain or store.domain))
        return web.json_response({"staff": res}, headers=_etag(cls["rev"]))

    async def r_settings_put(request, ident):
        body = await _body(request)
        cls, res = _update(request, ident, "settings.set", lambda c: model.set_settings(c, body),
                           detail={k: body.get(k) for k in ("week",) if k in body})
        week = model.course_week(cls, reg.now().astimezone(tz.zone(store.timetable().get("time_zone"))).date())
        return web.json_response({"settings": res, "week": week}, headers=_etag(cls["rev"]))

    # ── the teaching team: one class's session ──────────────────────
    def _class_slots(cid: str) -> list:
        snap = reg.snapshot()
        zone = tz.zone(snap["time_zone"])
        return [p for p in timetable.placed(snap["timetable"].get("slots") or [], zone) if p.slot["class"] == cid]

    async def r_teach(request, ident):
        """Today's slots and the next sessions of one class, with the private picks of its
        simulator slots, the start points, what the agent did, and the course week."""
        cid = request.match_info["cls"]
        cls, _ = get_cls(cid, ident)
        at = reg.now()
        zone = tz.zone(store.timetable().get("time_zone"))
        today = at.astimezone(zone).date()
        ps = _class_slots(cid)
        cur = [p for p in timetable.current(ps, at) if not p.slot.get("draft")]
        todays = [p for p in ps if p.start.astimezone(zone).date() == today]
        nxt = [p for p in timetable.upcoming(ps, at) if not p.slot.get("draft")][:6]
        picks = store.picks()
        agent_state = store.get_json("agent_state.json", {}) or {}
        sim_soon = [p for p in timetable.upcoming(ps, at - timedelta(hours=4)) if p.slot["kind"] == "sim"][:12]

        def v(p):
            d = timetable.view(p, at, staff=True)
            if p.slot["kind"] == "sim":
                d["pick"] = picks.get(p.id)
                d["agent"] = {k: (agent_state.get(k) or {}).get(p.id) for k in ("loaded", "saved")}
            return d
        return web.json_response({
            "at": tz.utc_iso(at), "class": {"id": cid, "title": cls["title"]},
            "role": "owner" if ident.instructor else ident.staff.get(cid),
            "week": model.course_week(cls, today), "settings": cls.get("settings") or {"week": None},
            "now": [v(p) for p in cur], "today": [v(p) for p in todays], "next": [v(p) for p in nxt],
            "sim_slots": [v(p) for p in sim_soon],
            "link_up": await reg.link_up(), "can_drive": reg.agent is not None,
            "scenarios": {c["id"]: c["scenarios"] for c in catalog.sim_configs()},
            "start_points": catalog.known_breakpoints(None if store.read_only else store.root),
        }, headers={"Cache-Control": "no-store"})

    def _sim_slot(cid: str, sid: str):
        p = next((p for p in _class_slots(cid) if p.id == sid), None)
        if p is None or p.slot["kind"] != "sim":
            raise ApiError(404, "not-found", "No simulator slot of this class with that id.")
        return p

    async def r_pick_get(request, ident):
        cid, sid = request.match_info["cls"], request.match_info["sid"]
        get_cls(cid, ident)
        _sim_slot(cid, sid)
        return web.json_response({"slot": sid, "pick": store.picks().get(sid)}, headers={"Cache-Control": "no-store"})

    async def r_pick_put(request, ident):
        cid, sid = request.match_info["cls"], request.match_info["sid"]
        get_cls(cid, ident)
        p = _sim_slot(cid, sid)
        body = await _body(request)
        names = body.get("failures") or []
        if not isinstance(names, list):
            raise ApiError(400, "bad-body", "failures: a list of scenario names")
        known = {s for c in catalog.sim_configs() if c["id"] == (p.slot.get("sim") or {}).get("config", "eosat1")
                 for s in c["scenarios"]}
        out = []
        for n in names[:8]:
            n = str(n or "").strip()[:80]
            if not n:
                continue
            if known and n not in known:
                raise ApiError(400, "bad-scenario", f"{n!r} is not a scenario of this configuration.")
            if n not in out:
                out.append(n)
        note = str(body.get("note") or "").strip()[:400]
        pick = {"failures": out, "note": note} if (out or note) else None
        res = store.set_pick(sid, pick, by=ident.account, cls=cid)
        return web.json_response({"slot": sid, "pick": res}, headers={"Cache-Control": "no-store"})

    async def r_drive(request, ident):
        """Drive the simulator during this class's slot: load a start point, freeze, resume,
        start or stop a scenario. Through the space link, as the instructor console does."""
        cid = request.match_info["cls"]
        get_cls(cid, ident)
        body = await _body(request)
        action = str(body.get("action") or "")
        if reg.agent is None:
            raise ApiError(409, "no-link", "This server does not drive the simulator (laptop or fixture run).")
        if not await reg.link_up():
            raise ApiError(409, "no-link", "The simulator is not connected. It runs only in simulator slots.")
        at = reg.now()
        ps = _class_slots(cid)
        p = next((x for x in ps if x.slot["kind"] == "sim" and not x.slot.get("draft")
                  and x.start - timedelta(minutes=15) <= at < x.end + timedelta(minutes=10)), None)
        if p is None and not ident.instructor:
            raise ApiError(409, "not-in-slot", "No simulator slot of this class is in force now.")
        sim = (p.slot.get("sim") if p else None) or {}
        name = str(body.get("name") or "").strip()[:120]
        if action == "load":
            allowed = {b["name"] for b in catalog.known_breakpoints(None if store.read_only else store.root)}
            allowed |= {(sim.get("start") or {}).get("name") or "", *(sim.get("also") or [])}
            ok_saved = name.startswith(f"{cid}-") and name.endswith("-end")
            if not name or (name not in allowed and not ok_saved):
                raise ApiError(400, "bad-breakpoint", "Choose one of the start points offered.")
            ok, why = await reg.agent.load(name)
            if ok and body.get("hold", True):
                await reg.agent.sim_command({"type": "freeze"})
        elif action in ("freeze", "resume"):
            ok, why = await reg.agent.sim_command({"type": action})
        elif action == "scenario":
            cfg = sim.get("config") or "eosat1"
            known = {x for c in catalog.sim_configs() if c["id"] == cfg for x in c["scenarios"]}
            if name not in known:
                raise ApiError(400, "bad-scenario", "Choose one of the scenarios offered.")
            ok, why = await reg.agent.sim_command({"type": "start_scenario", "name": name})
        elif action == "stop_scenario":
            ok, why = await reg.agent.sim_command({"type": "stop_scenario"})
        else:
            raise ApiError(400, "bad-action", "action: load, freeze, resume, scenario or stop_scenario")
        # the audit and the log name the action and the slot, never a scenario name
        store.audit(ident.account, f"sim.{action}", cls=cid,
                    detail={"slot": p.id if p else None, "ok": ok, **({"name": name} if action == "load" else {})})
        if not ok:
            raise ApiError(409, "sim-refused", f"The simulator did not do it ({why[:80]}).")
        return web.json_response({"done": action, "slot": p.id if p else None}, headers={"Cache-Control": "no-store"})

    # ── the owner: today and what needs attention ──────────────────
    async def r_today(request, ident):
        from . import attention
        snap = reg.snapshot()
        at = reg.now()
        return web.json_response(attention.today(snap, store, at=at, link_up=await reg.link_up()),
                                 headers={"Cache-Control": "no-store"})

    R = app.router
    R.add_get("/api/registry/me", handler(r_me))
    R.add_get("/api/registry/csrf", handler(r_csrf))
    R.add_get("/api/registry/catalog", handler(r_catalog))
    R.add_get("/api/registry/now", handler(r_now))
    R.add_get("/api/registry/timetable", handler(r_timetable))
    R.add_put("/api/registry/timetable", handler(r_tt_put, write=True, instructor=True))
    R.add_post("/api/registry/timetable/slots", handler(r_slot_add, write=True, instructor=True))
    R.add_put("/api/registry/timetable/slots/{sid}", handler(r_slot_put, write=True, instructor=True))
    R.add_delete("/api/registry/timetable/slots/{sid}", handler(r_slot_del, write=True, instructor=True))
    R.add_post("/api/registry/timetable/copy", handler(r_tt_copy, write=True, instructor=True))
    R.add_post("/api/registry/timetable/import", handler(r_tt_import, write=True, instructor=True))
    R.add_get("/api/registry/classes/{cls}", handler(r_class))
    R.add_get("/api/registry/classes/{cls}/design-roles", handler(r_design_get))
    R.add_put("/api/registry/classes/{cls}/design-roles", handler(r_design_put, write=True, teach=True))
    R.add_get("/api/registry/classes/{cls}/ops", handler(r_ops_get))
    R.add_put("/api/registry/classes/{cls}/ops", handler(r_ops_put, write=True, teach=True))
    R.add_get("/api/registry/classes/{cls}/teams", handler(r_teams_get))
    R.add_put("/api/registry/classes/{cls}/teams", handler(r_teams_put, write=True, teach=True))
    R.add_get("/api/registry/classes/{cls}/staged", handler(r_staged_get, teach=True))
    R.add_put("/api/registry/classes/{cls}/staged/{name}", handler(r_staged_put, write=True, teach=True))
    R.add_delete("/api/registry/classes/{cls}/staged/{name}", handler(r_staged_del, write=True, teach=True))
    R.add_post("/api/registry/classes/{cls}/staged/{name}/apply", handler(r_staged_apply, write=True, teach=True))
    R.add_put("/api/registry/classes/{cls}/missions", handler(r_missions_put, write=True, instructor=True))
    R.add_get("/api/registry/admin/classes", handler(r_classes, instructor=True))
    R.add_post("/api/registry/admin/classes", handler(r_class_create, write=True, instructor=True))
    R.add_put("/api/registry/admin/classes/{cls}/state", handler(r_class_state, write=True, instructor=True))
    R.add_get("/api/registry/admin/classes/{cls}/people", handler(r_people, instructor=True))
    R.add_post("/api/registry/admin/classes/{cls}/people", handler(r_person_add, write=True, instructor=True))
    R.add_put("/api/registry/admin/classes/{cls}/people/{pid}", handler(r_person_edit, write=True, instructor=True))
    R.add_delete("/api/registry/admin/classes/{cls}/people/{pid}", handler(r_person_del, write=True, instructor=True))
    R.add_post("/api/registry/admin/classes/{cls}/import", handler(r_import, write=True, instructor=True))
    R.add_post("/api/registry/admin/classes/{cls}/batches", handler(r_batch_new, write=True, instructor=True))
    R.add_get("/api/registry/admin/batches/{bid}", handler(r_batch_get, instructor=True))
    R.add_get("/api/registry/admin/accounts", handler(r_accounts, instructor=True))
    R.add_get("/api/registry/admin/platform", handler(r_platform, instructor=True))
    R.add_post("/api/registry/admin/platform/extend", handler(r_extend, write=True, instructor=True))
    R.add_post("/api/registry/admin/platform/session", handler(r_session, write=True, instructor=True))
    R.add_get("/api/registry/admin/audit", handler(r_audit, instructor=True))
    R.add_get("/api/registry/admin/today", handler(r_today, instructor=True))
    R.add_put("/api/registry/admin/classes/{cls}/staff", handler(r_staff_put, write=True, instructor=True))
    R.add_put("/api/registry/classes/{cls}/settings", handler(r_settings_put, write=True, teach=True))
    R.add_get("/api/registry/teach/{cls}", handler(r_teach, teach=True))
    R.add_get("/api/registry/teach/{cls}/picks/{sid}", handler(r_pick_get, teach=True))
    R.add_put("/api/registry/teach/{cls}/picks/{sid}", handler(r_pick_put, write=True, teach=True))
    R.add_post("/api/registry/teach/{cls}/sim", handler(r_drive, write=True, teach=True))


def from_env(*, domain: str, link_state=None, env=None) -> Registry:
    """The registry as the welcome page runs it, configured from the environment:

    ``SMO_REGISTRY_FIXTURE``     read this fixture (read-only) instead of the folder
    ``SMO_REGISTRY_DIR``         the folder (default ``workspace/registry`` beside ``sim/``)
    ``SMO_REGISTRY_IAP_AUDIENCES`` the welcome page's IAP audience (signed-header check)
    ``SMO_REGISTRY_BATCH_KEY``   the batch signing key (Secret Manager, via registry.env)
    ``SMO_REGISTRY_INSTRUCTORS`` extra instructor accounts (tests, fixture runs)
    """
    env = os.environ if env is None else env
    fx = env.get("SMO_REGISTRY_FIXTURE", "").strip()
    extra = frozenset(x.lower() for x in env.get("SMO_REGISTRY_INSTRUCTORS", "").replace(",", " ").split() if "@" in x)
    if fx:
        store = Store.from_fixture(Path(fx))
        extra = extra | frozenset(store._fixture.get("instructors") or [])
    else:
        root = Path(env.get("SMO_REGISTRY_DIR") or Path(__file__).resolve().parents[2] / "workspace" / "registry")
        store = Store(root, domain=domain or "c2o.live")
    verifier = None
    auds = env.get("SMO_REGISTRY_IAP_AUDIENCES", "").strip()
    if auds:
        from smo_common.web.iap_jwt import IapVerifier
        verifier = IapVerifier.from_env({**env, "SMO_IAP_AUDIENCES": auds})
    kv = env.get("SMO_REGISTRY_BATCH_KEY", "").strip()
    k = kv.encode() if len(kv) >= 32 else None
    secret = hashlib.sha256((k or b"") + b"c2o-csrf").digest() if k else None
    return Registry(store, domain=domain, link_state=link_state, verifier=verifier, extra_instructors=extra,
                    batch_key=k, csrf_secret=secret, env=env)
