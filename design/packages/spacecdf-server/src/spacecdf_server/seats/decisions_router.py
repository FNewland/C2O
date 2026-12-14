"""Decision log API (WP6). Under ``/api``.

    GET   /studies/{sid}/team/decisions                 ?scope=me|person|role|team &person= &role= &from= &to= &level=
    POST  /studies/{sid}/team/decisions                 {subject, choice, alternatives, rationale, links, ai_use, level, decision_id}
    PATCH /studies/{sid}/team/decisions/{id}            the author: {ai_use, rationale, links, alternatives}
    POST  /studies/{sid}/team/decisions/import-logbook  copy my logbook decisions of the last 7 days that belong
                                                        to this study (or to the create-mission wizard) into it
    GET   /studies/{sid}/team/decisions/export          same filters + format=pdf|json|csv|md, lang=en|fr

Who sees what: my own entries always; a role's entries: the people in the role, the instructor,
the session owner; the team's entries: anyone holding a role in the study and the instructor;
another person's entries: the instructor (and stand-alone, the session owner). Personal records
(kind ``record``, what a person wrote with "Record decision") are in the person's own export only:
role, team and instructor views show the team records (mission choices, proposals, reviews).
Dates: ``from`` / ``to`` as ``YYYY-MM-DD`` (Toronto days, ``to`` inclusive) or ISO times; without
them, this class week so far (from the latest class Monday).
"""
from __future__ import annotations

from datetime import date, datetime, time as dtime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field

from . import config as cfg
from . import decision_log as dl
from . import roles as rl
from . import store
from .service import SeatCtx, can_assign, seat_ctx

router = APIRouter()


async def _ctx(request: Request, study_id: str) -> SeatCtx:
    from .router import _study_or_404
    _study_or_404(study_id)
    return await seat_ctx(request, study_id)


def _writable(ctx: SeatCtx) -> None:
    """The team routes are outside the seat guard; a decision is still a write (API audit
    2026-12-14): refused on a review snapshot, in a frozen study and for an Observer."""
    if ctx.instructor:
        return
    if ctx.state.get("snapshot_of"):
        raise HTTPException(423, {"code": "snapshot_read_only", "message": "This is a read-only review snapshot"})
    if ctx.state.get("frozen"):
        raise HTTPException(423, {"code": "study_frozen", "message": "The instructor froze this study"})
    if ctx.enabled and ctx.held and ctx.active_kind == "observer":
        raise HTTPException(403, {"code": "observer_read_only", "message": "Observers have read-only access"})


def _when(v: str | None, end: bool) -> datetime | None:
    if not v:
        return None
    try:
        if len(v) == 10:
            d = date.fromisoformat(v)
            t = dtime(23, 59, 59) if end else dtime(0, 0)
            return datetime.combine(d, t, dl.TZ).astimezone(timezone.utc)
        dt = datetime.fromisoformat(v.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError as exc:
        raise HTTPException(422, {"code": "bad_date", "message": f"{v!r} is not a date (YYYY-MM-DD)"}) from exc


def _select(ctx: SeatCtx, scope: str, person: str | None, role: str | None) -> dict[str, Any]:
    """Resolve the scope and check the caller may read it."""
    if scope == "me" or (scope == "person" and (not person or person == ctx.person.id)):
        if ctx.person.anonymous:
            raise HTTPException(401, {"code": "anonymous", "message": "Sign in or enter a name first"})
        return {"scope": "person", "person_id": ctx.person.id, "seats": None, "name": ctx.person.name}
    if scope == "person":
        if not (ctx.instructor or can_assign(ctx)):
            raise HTTPException(403, {"code": "instructor_only", "message": "Only the instructor exports another person's decisions"})
        entry = (ctx.state.get("roster") or {}).get(person) or {}
        name = entry.get("name") or next((h["name"] for hs in (ctx.state.get("holdings") or {}).values() for h in hs
                                          if h["person_id"] == person), person)
        return {"scope": "person", "person_id": person, "seats": None, "name": name}
    if scope == "role":
        r = rl.find_role(ctx.state, role) if role else rl.role_of_seat(ctx.state, ctx.active)
        if r is None:
            raise HTTPException(404, {"code": "unknown_role", "message": "Name a role of this study"})
        member = any(s in ctx.held for s in r["seats"])
        if not (member or ctx.instructor or can_assign(ctx)):
            raise HTTPException(403, {"code": "not_in_role", "message": "Only the people in the role export its decisions"})
        return {"scope": "role", "person_id": None, "seats": list(r["seats"]), "role": r}
    if scope == "team":
        if not (ctx.held or ctx.instructor or can_assign(ctx) or not ctx.enabled):
            raise HTTPException(403, {"code": "no_seat", "message": "Join a role to export the team's decisions"})
        return {"scope": "team", "person_id": None, "seats": None}
    raise HTTPException(422, {"code": "bad_scope", "message": "scope must be me, person, role or team"})


async def _entries(request: Request, study_id: str, scope: str, person: str | None, role: str | None,
                   frm: str | None, to: str | None, level: str | None):
    ctx = await _ctx(request, study_id)
    sel = _select(ctx, scope, person, role)
    start, end = _when(frm, False), _when(to, True)
    if start is None and end is None:
        start, end = dl.default_range()
    lv = rl.norm_level(level) if level else None
    own = sel["scope"] == "person" and sel["person_id"] == ctx.person.id
    rows = await dl.list_entries(study_id, person_id=sel["person_id"], seats=sel["seats"], start=start, end=end, level=lv,
                                 include_private=own)
    return ctx, sel, start, end, rows


@router.get("/studies/{study_id}/team/decisions")
async def list_decisions(study_id: str, request: Request, scope: str = "me", person: str | None = None,
                         role: str | None = None, frm: str | None = Query(None, alias="from"),
                         to: str | None = None, level: str | None = None) -> dict:
    ctx, sel, start, end, rows = await _entries(request, study_id, scope, person, role, frm, to, level)
    return {"study_id": study_id, "scope": sel["scope"], "from": start.isoformat() if start else None,
            "to": end.isoformat() if end else None, "week": dl.week_of((end or datetime.now(timezone.utc)).astimezone(dl.TZ).date()),
            "entries": rows, "count": len(rows), "mine": ctx.person.id}


class LinkIn(BaseModel):
    label: str = Field("", max_length=200)
    url: str = Field("", max_length=500)
    where: str = Field("", max_length=120)


class AltIn(BaseModel):
    name: str = Field(..., max_length=200)
    summary: str = Field("", max_length=400)
    chosen: bool = False


class DecisionIn(BaseModel):
    subject: str = Field(..., min_length=1, max_length=240)
    choice: str = Field(..., min_length=1, max_length=4000)
    alternatives: list[AltIn] = Field(default_factory=list, max_length=20)
    rationale: str = Field("", max_length=8000)
    links: list[LinkIn] = Field(default_factory=list, max_length=12)
    ai_use: str = Field("", max_length=2000)
    level: str = Field("", max_length=16)
    decision_id: str = Field("", max_length=40)


@router.post("/studies/{study_id}/team/decisions", status_code=201)
async def post_decision(study_id: str, body: DecisionIn, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    if ctx.person.anonymous:
        raise HTTPException(401, {"code": "anonymous", "message": "Sign in or enter a name first"})
    if ctx.enabled and not (ctx.held or ctx.instructor):
        raise HTTPException(403, {"code": "no_seat", "message": "Join a role to record a decision"})
    _writable(ctx)
    e = await dl.add_entry(study_id, person=ctx.person, seat_id=ctx.active or ("instructor" if ctx.instructor else ""),
                           kind="record", subject=body.subject, choice=body.choice,
                           alternatives=[a.model_dump() for a in body.alternatives], rationale=body.rationale,
                           links=[lk.model_dump() for lk in body.links], ai_use=body.ai_use, level=body.level,
                           decision_id=body.decision_id)
    await store.log_event(study_id, ctx.active or "", ctx.person, "decision", body.subject[:200], {"entry_id": e["id"]})
    return e


class DecisionPatch(BaseModel):
    ai_use: str | None = Field(None, max_length=2000)
    rationale: str | None = Field(None, max_length=8000)
    links: list[LinkIn] | None = None
    alternatives: list[AltIn] | None = None


@router.patch("/studies/{study_id}/team/decisions/{entry_id}")
async def patch_decision(study_id: str, entry_id: str, body: DecisionPatch, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    e = await dl.get_entry(entry_id)
    if e is None or e["study_id"] != study_id:
        raise HTTPException(404, "Decision not found")
    if e["person_id"] != ctx.person.id:
        raise HTTPException(403, {"code": "not_author", "message": "Only the person who made the decision edits it"})
    _writable(ctx)
    fields = body.model_dump(exclude_none=True)
    if body.links is not None:
        fields["links"] = [lk.model_dump() for lk in body.links]
    if body.alternatives is not None:
        fields["alternatives"] = [a.model_dump() for a in body.alternatives]
    return await dl.update_entry(entry_id, fields) or e


@router.post("/studies/{study_id}/team/decisions/import-logbook")
async def import_logbook(study_id: str, request: Request) -> dict:
    """Copy the caller's logbook decisions of the last 7 days that were recorded in this study or
    in the create-mission wizard (before the study existed) into the study decision log. Entries
    already copied are skipped. Run by the create-mission page right after the study exists."""
    from ..logbook.router import identify
    from ..logbook.store import parse_ts
    from ..logbook.router import store as lb_store
    ctx = await _ctx(request, study_id)
    if ctx.person.anonymous:
        raise HTTPException(401, {"code": "anonymous", "message": "Sign in or enter a name first"})
    _writable(ctx)
    ident = identify(request)
    cutoff = datetime.now(timezone.utc) - timedelta(days=7)
    copied = 0
    for entry in lb_store.folded(ident.person_id).newest_first():
        if entry.get("kind") != "decision":
            continue
        c = entry.get("context") if isinstance(entry.get("context"), dict) else {}
        ours = c.get("study_id") == study_id or (not c.get("study_id") and str(c.get("step") or "").startswith("wizard:"))
        ts = parse_ts(entry.get("ts"))
        if not ours or (ts and ts < cutoff):
            continue
        ref = f"logbook:{entry.get('id')}"
        if await dl.has_source(study_id, ref):
            continue
        f = dl.from_logbook(entry)
        await dl.add_entry(study_id, person=ctx.person, seat_id=ctx.active or "", kind="record", source_ref=ref,
                           ts=ts, **f)
        copied += 1
    return {"copied": copied}


@router.get("/studies/{study_id}/team/decisions/export")
async def export_decisions(study_id: str, request: Request, scope: str = "me", person: str | None = None,
                           role: str | None = None, frm: str | None = Query(None, alias="from"), to: str | None = None,
                           level: str | None = None, format: str = Query("pdf", pattern="^(pdf|json|csv|md)$"),
                           lang: str = Query("en", pattern="^(en|fr)$")):
    from ..routers.studies import get_study_store
    ctx, sel, start, end, rows = await _entries(request, study_id, scope, person, role, frm, to, level)
    study = get_study_store().get(study_id)
    study_name = getattr(study, "name", "") or study_id
    end_local = (end or datetime.now(timezone.utc)).astimezone(dl.TZ)
    week = dl.week_of(end_local.date())
    L = dl._L[lang]
    c = "\u00a0:" if lang == "fr" else ":"
    if sel["scope"] == "person":
        roster = (ctx.state.get("roster") or {}).get(sel["person_id"]) or {}
        family, given = dl.split_name(sel["name"], roster)
        fname = dl.file_name(scope="person", week=week, fmt=format, family=family, given=given)
        who = sel["name"]
        roles_held = sorted({cfg.label(e["seat_id"]).get(lang, e["seat_id"]) for e in rows if e["seat_id"]})
        scope_label = f"{L['person']}{c} {who}" + (f" · {L['role']}{c} {', '.join(roles_held)}" if roles_held else "")
    elif sel["scope"] == "role":
        rlab = sel["role"]["label"].get(lang) or sel["role"]["key"]
        fname = dl.file_name(scope="role", week=week, fmt=format, team=study_name, role=sel["role"]["key"].split("+")[0])
        who, scope_label = rlab, f"{L['role']}{c} {rlab}"
    else:
        fname = dl.file_name(scope="team", week=week, fmt=format, team=study_name)
        who, scope_label = study_name, L["team"]
    period = f"{start.astimezone(dl.TZ):%Y-%m-%d} – {end_local:%Y-%m-%d}" if start else f"– {end_local:%Y-%m-%d}"
    meta = {"study_id": study_id, "study_name": study_name, "who": who, "scope": sel["scope"], "scope_label": scope_label,
            "period": period, "week": week, "from": start.isoformat() if start else None, "to": end.isoformat() if end else None,
            "exported": datetime.now(timezone.utc).astimezone(dl.TZ).strftime("%Y-%m-%d %H:%M"), "file_name": fname,
            "lang": lang}
    await store.log_event(study_id, ctx.active or "", ctx.person, "decision_export", fname,
                          {"scope": sel["scope"], "count": len(rows), "format": format})
    disp = {"Content-Disposition": f'attachment; filename="{fname}"'}
    if format == "json":
        return Response(dl.to_json(rows, meta), media_type="application/json", headers=disp)
    if format == "csv":
        return Response("﻿" + dl.to_csv(rows, lang), media_type="text/csv; charset=utf-8", headers=disp)
    if format == "md":
        return Response(dl.to_markdown(rows, meta, lang), media_type="text/markdown; charset=utf-8", headers=disp)
    try:
        pdf = dl.to_pdf(rows, meta, lang)
    except ImportError as exc:
        raise HTTPException(501, {"code": "pdf_unavailable",
                                  "message": "PDF needs the reportlab package on the server (pip install reportlab); "
                                             "use format=md or json meanwhile"}) from exc
    return Response(pdf, media_type="application/pdf", headers=disp)
