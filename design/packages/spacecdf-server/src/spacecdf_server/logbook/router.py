"""FastAPI routes for the logbook: /api/logbook (LOGBOOK_SPEC.md §3).

Same paths and JSON shapes as the ops tools' aiohttp implementation. No auth
beyond identity: behind IAP the signed-in email, otherwise the ``c2o_lb``
browser cookie. Handlers are plain ``def`` so FastAPI runs the (small,
flock'd) file I/O in its thread pool.
"""
from __future__ import annotations

import json
import re
from typing import Any

from fastapi import APIRouter, Body, Query, Request, Response
from fastapi.responses import JSONResponse

from . import decisions as dec_mod
from . import export as export_mod
from . import prefill as prefill_mod
from . import worksheets as ws_mod
from .store import (
    COOKIE_MAX_AGE, COOKIE_NAME, ENTRY_LIMIT, IAP_HEADER, LANGS, TEXT_LIMIT, TOOLS, LogbookError,
    LogbookStore,
    fold, iso, new_local_id, now_utc, parse_ts, person_from_cookie, person_from_iap,
)

TOOL = "design"
router = APIRouter()
store = LogbookStore()


class Identity:
    __slots__ = ("person_id", "local", "new_cookie")

    def __init__(self, person_id: str, local: bool, new_cookie: bool):
        self.person_id = person_id
        self.local = local
        self.new_cookie = new_cookie

    def label(self, lang: str = "en") -> str:
        return export_mod.s("this_browser", lang) if self.local else self.person_id


def _export_label(request: Request, ident: "Identity", lang: str) -> str:
    """Who a downloaded logbook belongs to, as written on it: the person's name. Behind the
    sign-in proxy the logbook id is the sign-in address, which is left out of exports (owner
    ruling 2026-12-14); the name sent with the request (or made from the id) stands in for it."""
    if ident.local:
        return ident.label(lang)
    try:
        from ..seats.identity import person as seat_person
        name = (seat_person(request).name or "").strip()
    except Exception:  # noqa: BLE001
        name = ""
    return name or export_mod.s("person", lang)


def identify(request: Request) -> Identity:
    email = person_from_iap(request.headers.get(IAP_HEADER))
    if email:
        return Identity(email, local=False, new_cookie=False)
    pid = person_from_cookie(request.cookies.get(COOKIE_NAME))
    if pid:
        return Identity(pid, local=True, new_cookie=False)
    return Identity(new_local_id(), local=True, new_cookie=True)


def _set_cookie(request: Request, response: Response, ident: Identity) -> None:
    """(Re)issue the browser cookie; sliding 30-day Max-Age. Not set behind IAP."""
    if not ident.local:
        return
    response.set_cookie(COOKIE_NAME, ident.person_id, max_age=COOKIE_MAX_AGE, path="/",
                        samesite="lax", httponly=True, secure=request.url.scheme == "https")


def _error(e: LogbookError, request: Request, ident: Identity) -> JSONResponse:
    resp = JSONResponse({"detail": e.message}, status_code=e.status)
    _set_cookie(request, resp, ident)
    return resp


def _summary(ident: Identity, tool: str | None, since: str | None, lang: str) -> dict:
    f = store.folded(ident.person_id)
    entries = f.newest_first()
    total = len(entries)
    if tool:
        entries = [e for e in entries if e.get("tool") == tool]
    since_dt = parse_ts(since) if since else None
    if since_dt:
        entries = [e for e in entries if (parse_ts(e.get("ts")) or since_dt) > since_dt]
    exp = store.expires_at(f)
    held = store.held_until(f)
    return {
        # the course hold, when it sets the deletion date (the footer then says so, UI audit L1)
        "held_until": iso(held) if held else None,
        "person": {"id_label": ident.label(lang), "local": ident.local},
        "retention_h": _num(store.retention_h),
        "max_age_h": _num(store.max_age_h),
        "expires_at": iso(exp) if exp else None,
        "last_write": iso(f.last_write) if f.last_write else None,
        "last_download": iso(f.last_download) if f.last_download else None,
        "entries": entries,
        "count": total,          # every live entry, as smo-common (filters only narrow `entries`)
        # Extras beyond the spec table (smo-common sends the same first three):
        "unsaved": f.unsaved,    # added or edited since the last download
        "max_entries": ENTRY_LIMIT,
        "max_text": TEXT_LIMIT,
        "total": total,
    }


def _num(x: float) -> float | int:
    return int(x) if float(x).is_integer() else x


def _lang(value: str | None) -> str:
    return value if value in LANGS else "en"


@router.get("")
def get_logbook(request: Request, response: Response,
                tool: str | None = Query(None), since: str | None = Query(None),
                lang: str | None = Query(None)):
    ident = identify(request)
    _set_cookie(request, response, ident)
    return _summary(ident, tool, since, _lang(lang))


@router.delete("")
def delete_logbook(request: Request, response: Response):
    ident = identify(request)
    _set_cookie(request, response, ident)
    return {"ok": True, "deleted": store.delete_all(ident.person_id)}


async def _mirror_decision(request: Request, entry: Any) -> None:
    """WP6: a decision recorded while a study is open is copied to the study decision log
    (seats/decision_log.py) with the person and the active role, so the weekly decision-log
    export does not depend on this logbook's 48-hour retention. Never fails the request."""
    try:
        if not isinstance(entry, dict) or entry.get("kind") != "decision":
            return
        sid = (entry.get("context") or {}).get("study_id")
        if not sid:
            return
        from ..routers.studies import get_study_store
        if get_study_store().get(sid) is None:
            return
        from ..seats import decision_log as dl
        from ..seats.service import seat_ctx
        ctx = await seat_ctx(request, sid)
        if ctx.person.anonymous:
            return
        ref = f"logbook:{entry.get('id')}"
        f = dl.from_logbook(entry)
        existing = [e for e in await dl.list_entries(sid, person_id=ctx.person.id) if e["source_ref"] == ref]
        if existing:
            await dl.update_entry(existing[0]["id"], {k: f[k] for k in ("subject", "choice", "rationale", "ai_use",
                                                                         "alternatives")})
        else:
            await dl.add_entry(sid, person=ctx.person, seat_id=ctx.active or "", kind="record", source_ref=ref,
                               ts=parse_ts(entry.get("ts")), **f)
    except Exception:  # noqa: BLE001
        import logging
        logging.getLogger(__name__).warning("decision not mirrored to the study log", exc_info=True)


@router.post("/entries", status_code=201)
async def add_entry(request: Request, response: Response, body: Any = Body(...)):
    from starlette.concurrency import run_in_threadpool
    entry = await run_in_threadpool(_add_entry_sync, request, response, body)
    await _mirror_decision(request, entry)
    return entry


def _add_entry_sync(request: Request, response: Response, body: Any):
    ident = identify(request)
    try:
        if isinstance(body, dict):
            body.setdefault("tool", TOOL)
            ws = body.get("worksheet")
            if isinstance(ws, dict) and ws.get("id"):
                # Self-contained exports (as smo-common): keep the question with the answer.
                title, q_text, _ = ws_mod.lookup()(str(ws["id"]), str(ws.get("q") or ""), _lang(body.get("lang")))
                if title:
                    ws.setdefault("title", title)
                if q_text:
                    ws.setdefault("q_text", q_text)
            if body.get("record") is not None:
                _decision_body(body, _lang(body.get("lang")))
        entry = store.add(ident.person_id, body)
    except LogbookError as e:
        return _error(e, request, ident)
    _set_cookie(request, response, ident)
    return entry


@router.patch("/entries/{entry_id}")
async def edit_entry(entry_id: str, request: Request, response: Response, body: Any = Body(...)):
    from starlette.concurrency import run_in_threadpool
    entry = await run_in_threadpool(_edit_entry_sync, entry_id, request, response, body)
    if isinstance(entry, dict):
        await _mirror_decision(request, entry)
    return entry


def _edit_entry_sync(entry_id: str, request: Request, response: Response, body: Any):
    ident = identify(request)
    try:
        if not isinstance(body, dict):
            raise LogbookError(400, "body must be {text}")
        record = None
        if body.get("record") is not None:
            _decision_body(body, _lang(body.get("lang")))
            record = body["record"]
        entry = store.edit(ident.person_id, entry_id, body.get("text"), checked=body.get("checked"),
                           record=record)
    except LogbookError as e:
        return _error(e, request, ident)
    _set_cookie(request, response, ident)
    return entry


@router.delete("/entries/{entry_id}")
def delete_entry(entry_id: str, request: Request, response: Response):
    ident = identify(request)
    try:
        store.delete(ident.person_id, entry_id)
    except LogbookError as e:
        return _error(e, request, ident)
    _set_cookie(request, response, ident)
    return {"ok": True}


def _decision_body(body: dict, lang: str) -> None:
    """A decision record: validate it, fill the catalogue facts, and make the
    entry self-describing for every reader (text, worksheet, context)."""
    record = dec_mod.clean_record(body.get("record"))
    lookup = ws_mod.lookup()
    record = dec_mod.complete(record, lang, lookup)
    if not (record.get("choice") or record.get("rationale")):
        raise LogbookError(400, "Write at least the choice or the rationale.")
    body["record"] = record
    body["kind"] = "decision"
    body["text"] = dec_mod.render_text(record, lang)
    ref = dec_mod.worksheet_ref(record, lang, lookup)
    if ref:
        body["worksheet"] = ref
    ctx = body.get("context") if isinstance(body.get("context"), dict) else {}
    body["context"] = {**ctx, "decision_id": record["decision_id"]}


_WS_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


@router.get("/export")
def export_logbook(request: Request, format: str = Query("md"), lang: str | None = Query(None),
                   tz: str | None = Query(None), worksheet: str | None = Query(None),
                   study_id: str | None = Query(None), inline: int = Query(0),
                   frm: str | None = Query(None, alias="from"), to: str | None = Query(None)):
    """WP6: ``from`` / ``to`` (YYYY-MM-DD, Toronto days, ``to`` inclusive) keep the entries of that
    period (the weekly submission); with ``study_id`` the header names the person, their roles and
    the mission, and the file is named by WP1's rule ``ON27_W<week>_DL_<Family>_<Given>.<fmt>``."""
    ident = identify(request)
    fmt = format if format in export_mod.RENDERERS else None
    if fmt is None:
        return _error(LogbookError(400, "format must be md, html or json"), request, ident)
    if worksheet is not None and not _WS_ID.match(worksheet):
        return _error(LogbookError(400, "worksheet must be a worksheet id"), request, ident)
    lg = _lang(lang)
    now = now_utc()
    f = store.folded(ident.person_id)
    entries = list(f.entries.values())
    rng = _range(frm, to)
    if rng is None:
        return _error(LogbookError(400, "from and to must be dates (YYYY-MM-DD)"), request, ident)
    start, end = rng
    if start or end:
        entries = [e for e in entries if (not start or (parse_ts(e.get("ts")) or now) >= start)
                   and (not end or (parse_ts(e.get("ts")) or now) <= end)]
    who = _who(request, ident, study_id, lg)
    lookup = ws_mod.lookup()
    decisions = dec_mod.localised(lg, entries, study_id, lookup)
    render, media = export_mod.RENDERERS[fmt]
    text = render(entries=entries, person_label=who["label"] or _export_label(request, ident, lg), exported_at=now,
                  expires_at=store.expires_at(f), retention_h=store.retention_h, lang=lg,
                  lookup=lookup, tz=export_mod.zone(tz), decisions=decisions, worksheet=worksheet,
                  parts_of=ws_mod.parts())
    # Only the whole logbook counts as "downloaded": one worksheet (or a copy
    # to the clipboard) leaves the rest of it unsaved.
    if f.entries and not worksheet and not (start or end):
        store.mark_downloaded(ident.person_id, fmt, now=now)
    stem = f"c2o-{worksheet}" if worksheet else "c2o-logbook"
    name = f"{stem}-{now.strftime('%Y%m%d-%H%M')}.{fmt}"
    if study_id and not worksheet and who["name"]:
        from ..seats import decision_log as dl
        fam, giv = dl.split_name(who["name"], who.get("roster"))
        week = dl.week_of(((end or now).astimezone(dl.TZ)).date())
        name = dl.file_name(scope="person", week=week, fmt=fmt, family=fam, given=giv)
    resp = Response(content=text.encode("utf-8"), media_type=media, headers={
        "Content-Disposition": f'{"inline" if inline else "attachment"}; filename="{name}"',
        "Cache-Control": "no-store",
    })
    _set_cookie(request, resp, ident)
    return resp


def _range(frm: str | None, to: str | None):
    from datetime import date, datetime as _dt, time as _time, timezone as _tz
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("America/Toronto")
    try:
        start = _dt.combine(date.fromisoformat(frm), _time(0, 0), tz).astimezone(_tz.utc) if frm else None
        end = _dt.combine(date.fromisoformat(to), _time(23, 59, 59), tz).astimezone(_tz.utc) if to else None
    except ValueError:
        return None
    return start, end


def _who(request: Request, ident: Identity, study_id: str | None, lang: str) -> dict:
    """Name, roles and mission for the export header (seat identity of the same request)."""
    from ..seats import config as seat_cfg, roles as rl, store as seat_store
    from ..seats.identity import person_from_headers
    p = person_from_headers(request.headers)
    out: dict = {"name": "" if p.anonymous or p.name == "Guest" else p.name, "label": "", "roster": None}
    if not study_id:
        return out          # the export keeps the account (or "this browser") as before
    state = seat_store.peek_team(study_id) or {}
    out["roster"] = (state.get("roster") or {}).get(p.id)
    roles = [r for r in rl.roles(state) if r["key"] in rl.roles_of_person(state, p.id)] if state.get("enabled") else []
    mission = ""
    try:
        from ..routers.studies import get_study_store
        st = get_study_store().get(study_id)
        mission = getattr(st, "name", "") or ""
    except Exception:  # noqa: BLE001
        pass
    parts = [out["name"] or ident.label(lang)]
    if roles:
        parts.append(", ".join(r["label"].get(lang) or r["key"] for r in roles))
    if mission:
        parts.append(mission)
    out["label"] = " · ".join(parts)
    return out


@router.get("/decisions")
def get_decisions(request: Request, response: Response, study_id: str | None = Query(None),
                  lang: str | None = Query(None), gate: str | None = Query(None),
                  level: str | None = Query(None), seat: str | None = Query(None)):
    """The decision catalogue in ``lang``, with this person's status for ``study_id``.

    ``gate`` (a UI gate id, ``mcr`` = MDR): adds ``due`` — the decisions that
    must be recorded by that review (cumulative), for the gate review panel.
    WP6: every decision carries a ``level`` (from its owning seat: mission, system or subsystem);
    ``level`` (mission … unit) and ``seat`` narrow the list to the level and role in work.
    """
    from ..seats.roles import norm_level, seat_level
    ident = identify(request)
    _set_cookie(request, response, ident)
    lg = _lang(lang)
    entries = list(store.folded(ident.person_id).entries.values())
    profile = _study_gate_profile(study_id)
    out = dec_mod.localised(lg, entries, study_id, ws_mod.lookup(), profile=profile)
    for d in out.get("decisions") or []:
        d.setdefault("level", seat_level(d.get("seat")) or "mission")
    lv = norm_level(level) if level else None
    if lv or seat:
        out["decisions"] = [d for d in out.get("decisions") or []
                            if (not lv or d["level"] == lv) and (not seat or d.get("seat") == seat)]
    from ..services import gate_profiles as gp
    pg = gp.gate_of(profile, gate) if gate else None
    if pg:
        due = set(gp.due_canonical(pg))
        items = [d for d in out["decisions"] if d["ecss_gate"] in due]
        out["due"] = {"gate": pg["id"], "short": pg.get("short") or pg["id"].upper(), "total": len(items),
                      "open": [d["id"] for d in items if d["status"] == "open"],
                      "recorded": [d["id"] for d in items if d["status"] == "recorded"]}
    return out


def _study_gate_profile(study_id: str | None) -> dict:
    """The study's gate profile (WP6); the default profile without a study."""
    from ..services import gate_profiles as gp
    study = None
    if study_id:
        try:
            from ..routers.studies import get_study_store
            study = get_study_store().get(study_id)
        except Exception:  # noqa: BLE001
            study = None
    return gp.get_profile(getattr(study, "gate_profile", "") or None)


@router.get("/decisions/{decision_id}/prefill")
async def get_decision_prefill(decision_id: str, request: Request, response: Response,
                               study_id: str | None = Query(None), lang: str | None = Query(None)):
    """What SpaceCDF can fill in for this decision from the study's current state."""
    ident = identify(request)
    _set_cookie(request, response, ident)
    d = dec_mod.by_id().get(decision_id)
    if d is None:
        resp = JSONResponse({"detail": "no such decision"}, status_code=404)
        _set_cookie(request, resp, ident)
        return resp
    return {"decision_id": decision_id, "study_id": study_id,
            **await prefill_mod.prefill(d, study_id, _lang(lang))}


@router.get("/worksheets")
def get_worksheets(request: Request, response: Response,
                   tool: str | None = Query(None), context: str | None = Query(None),
                   lang: str | None = Query(None), all: int = Query(0)):
    ident = identify(request)
    _set_cookie(request, response, ident)
    tool = tool if tool in TOOLS else TOOL
    try:
        ctx = json.loads(context) if context else {}
    except json.JSONDecodeError:
        ctx = {}
    if not isinstance(ctx, dict):
        ctx = {}
    lg = _lang(lang)
    sheets = ws_mod.for_context(tool, ctx, lg, include_all=bool(all))
    # Which questions this person has already answered (entry ids, newest first).
    answered: dict[str, dict[str, list[str]]] = {}
    for e in fold(store.read_records(ident.person_id)).newest_first():
        w = e.get("worksheet") or {}
        if e.get("kind") == "worksheet" and w.get("id"):
            answered.setdefault(str(w["id"]), {}).setdefault(str(w.get("q")), []).append(e["id"])
    for s in sheets:
        s["answered"] = answered.get(s["id"], {})
    return {"tool": tool, "lang": lg, "context": ctx, "worksheets": sheets}
