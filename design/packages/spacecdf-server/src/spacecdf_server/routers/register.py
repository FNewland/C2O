"""The parameter register (December 2026; ``services/parameter_register.py``,
docs/plan_2026-12/PARAMETER_REGISTER.md). Mounted under ``/api``.

Reading (open to whoever may read the study, as every study GET):

* ``GET  /studies/{sid}/register``                          the master list (``?slow=1`` also computes the
                                                            entries that need the contact prediction)
* ``GET  /studies/{sid}/register/history?keys=a,b``         time series of one or more parameters + markers
* ``GET  /studies/{sid}/register/requests``                 requests for change (``?status=pending|accepted|
                                                            rejected|withdrawn|all``, ``?key=``)
* ``GET  /studies/{sid}/register/parameters/{key}``         one parameter: its values, baselines, requests, history
* ``GET  /studies/{sid}/register/export``                   "mission values" for the tools site
                                                            (``?format=json|yaml``, ``?download=1``); in a study
                                                            with seats only its team and the instructor

Writing (under ``/team/`` so the seat guard leaves the checks to these routes, as the proposals):

* ``POST /studies/{sid}/team/register/requests``                    ``{key, value, reason, title?}``  anyone on the team
* ``POST /studies/{sid}/team/register/requests/{id}/agree``         ``{decision: agree|object, note}``  the owning seat
* ``POST /studies/{sid}/team/register/requests/{id}/decide``        ``{decision: approve|reject, reason}``  Systems, once
                                                                    the owning seat agreed; the instructor at any time
* ``POST /studies/{sid}/team/register/requests/{id}/withdraw``      the author
* ``PUT  /studies/{sid}/team/register/parameters/{key}``            ``{value, reason}``  without a request: the
                                                                    instructor, or anyone in a study without seats
* ``POST /studies/{sid}/team/register/sample``                      record the current values now (``{slow: true}``
                                                                    includes the data budget)
* ``POST /instructor/register-example``                             the instructor: create the EOSAT-1 example
                                                                    study with its seeded register history
"""
from __future__ import annotations

from typing import Any

import yaml
from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field

from ..services import parameter_register as reg
from ._lookup import study_or_404

router = APIRouter()


def _http(exc: reg.RegisterError) -> HTTPException:
    return HTTPException(exc.status, {"code": exc.code, "message": str(exc), **exc.extra})


async def _ctx(request: Request, study_id: str):
    study_or_404(study_id)
    from ..seats.service import seat_ctx
    return await seat_ctx(request, study_id)


def _read_only(ctx) -> None:
    if ctx.state.get("snapshot_of"):
        raise HTTPException(423, {"code": "snapshot_read_only", "message": "This is a read-only review snapshot"})


@router.get("/studies/{study_id}/register")
async def get_register(study_id: str, request: Request, slow: bool = Query(False)) -> dict:
    ctx = await _ctx(request, study_id)
    try:
        return await reg.view(ctx, slow=slow)
    except reg.RegisterError as exc:
        raise _http(exc) from exc


@router.get("/studies/{study_id}/register/history")
async def get_history(study_id: str, keys: str = Query(..., min_length=1, max_length=2000)) -> dict:
    study_or_404(study_id)
    wanted = [k.strip() for k in keys.split(",") if k.strip()][:12]
    try:
        return await reg.history(study_id, wanted)
    except reg.RegisterError as exc:
        raise _http(exc) from exc


@router.get("/studies/{study_id}/register/requests")
async def get_requests(study_id: str, request: Request, status: str = Query("all", pattern="^(all|pending|accepted|rejected|withdrawn)$"),
                       key: str | None = None) -> dict:
    ctx = await _ctx(request, study_id)
    got = await reg.list_requests(study_id, key=key, status=None if status == "all" else status)
    got.sort(key=lambda pc: pc.get("created_at") or "", reverse=True)
    return {"study_id": study_id, "requests": [reg.request_view(pc, ctx) for pc in got], "count": len(got)}


@router.get("/studies/{study_id}/register/parameters/{key}")
async def get_parameter(study_id: str, key: str, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    try:
        return await reg.detail(ctx, key)
    except reg.RegisterError as exc:
        raise _http(exc) from exc


@router.get("/studies/{study_id}/register/export")
async def export_register(study_id: str, request: Request, format: str = Query("json", pattern="^(json|yaml)$"),
                          download: bool = Query(False)):
    """The register as the tools site reads it. In a study with seats, only its team (a person
    who holds a seat or is on its roster) and the instructor take the file."""
    ctx = await _ctx(request, study_id)
    if not reg.is_member(ctx):
        raise HTTPException(403, {"code": "team_only", "message": "Only the study's team exports its mission values"})
    try:
        doc = await reg.export(study_id, record=not ctx.state.get("snapshot_of"))
    except reg.RegisterError as exc:
        raise _http(exc) from exc
    if format == "json" and not download:
        return doc
    import json
    text = (yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=110) if format == "yaml"
            else json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    headers = {"Content-Disposition": f'attachment; filename="mission_values_{study_id}.{format}"'} if download else {}
    return Response(content=text, media_type="application/x-yaml" if format == "yaml" else "application/json",
                    headers=headers)


class RequestIn(BaseModel):
    key: str = Field(..., min_length=1, max_length=64)
    value: Any = None
    reason: str = Field("", max_length=8000)
    title: str = Field("", max_length=240)


@router.post("/studies/{study_id}/team/register/requests", status_code=201)
async def raise_request(study_id: str, body: RequestIn, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _read_only(ctx)
    try:
        pc = await reg.raise_request(ctx, body.key, body.value, body.reason, body.title)
    except reg.RegisterError as exc:
        raise _http(exc) from exc
    return reg.request_view(pc, ctx)


class AgreeIn(BaseModel):
    decision: str = Field(..., pattern="^(agree|object)$")
    note: str = Field("", max_length=4000)


@router.post("/studies/{study_id}/team/register/requests/{request_id}/agree")
async def agree_request(study_id: str, request_id: str, body: AgreeIn, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _read_only(ctx)
    try:
        return reg.request_view(await reg.agree_request(ctx, request_id, body.decision, body.note), ctx)
    except reg.RegisterError as exc:
        raise _http(exc) from exc


class DecideIn(BaseModel):
    decision: str = Field(..., pattern="^(approve|reject)$")
    reason: str = Field("", max_length=4000)


@router.post("/studies/{study_id}/team/register/requests/{request_id}/decide")
async def decide_request(study_id: str, request_id: str, body: DecideIn, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _read_only(ctx)
    try:
        out = await reg.decide_request(ctx, request_id, body.decision, body.reason)
    except reg.RegisterError as exc:
        raise _http(exc) from exc
    return {**reg.request_view(out["request"], ctx), "applied": out["applied"], "override": out["override"]}


@router.post("/studies/{study_id}/team/register/requests/{request_id}/withdraw")
async def withdraw_request(study_id: str, request_id: str, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _read_only(ctx)
    try:
        return reg.request_view(await reg.withdraw_request(ctx, request_id), ctx)
    except reg.RegisterError as exc:
        raise _http(exc) from exc


class SetIn(BaseModel):
    value: Any = None
    reason: str = Field("", max_length=4000)


@router.put("/studies/{study_id}/team/register/parameters/{key}")
async def set_parameter(study_id: str, key: str, body: SetIn, request: Request) -> dict:
    """Set a value without a request: the instructor (an override, logged as one), or anyone in a
    study without seats. Everyone else raises a request."""
    ctx = await _ctx(request, study_id)
    _read_only(ctx)
    try:
        reg.entry(key)
    except reg.RegisterError as exc:
        raise _http(exc) from exc
    if not reg.may_set_directly(ctx):
        raise HTTPException(403, {"code": "request_required",
                                  "message": "Raise a request for change: the owning seat agrees and Systems decides"})
    if ctx.enabled and len(body.reason.strip()) < 3:
        raise HTTPException(422, {"code": "reason_required", "message": "Give the reason for the override"})
    seat = "instructor" if (ctx.enabled and ctx.instructor) else (ctx.active or "")
    try:
        out = await reg.apply_value(study_id, key, body.value, cause="override" if ctx.enabled else "direct",
                                    person=ctx.person, seat=seat, note=body.reason.strip()[:500])
    except reg.RegisterError as exc:
        raise _http(exc) from exc
    if ctx.enabled:
        from ..seats import store
        await store.log_event(study_id, seat, ctx.person, "edit", key, {
            "kind": "register", "register_key": key, "override": True, "reason": body.reason[:500],
            "new": {"value": body.value}})
    await reg._broadcast(study_id, {"keys": [key]})
    return {"key": key, **out}


class SampleIn(BaseModel):
    slow: bool = False


@router.post("/studies/{study_id}/team/register/sample")
async def sample_now(study_id: str, request: Request, body: SampleIn | None = None) -> dict:
    """Record the current values now (the page's Refresh). Any member of the team."""
    ctx = await _ctx(request, study_id)
    _read_only(ctx)
    if not reg.is_member(ctx):
        raise HTTPException(403, {"code": "team_only", "message": "Only the study's team records its values"})
    new = await reg.sample(study_id, slow=bool(body and body.slow), attribute=True)
    return {"study_id": study_id, "recorded": len(new), "keys": sorted({r["key"] for r in new})}


@router.post("/instructor/register-example", status_code=201)
async def create_register_example(request: Request) -> dict:
    """Create the EOSAT-1 worked example as a new study with a seeded register history
    (``services/register_example.py``, ``configs/examples/eosat1_register.yaml``). Instructor only."""
    from ..seats.service import require_instructor
    await require_instructor(request)
    from ..services import register_example
    try:
        return await register_example.build()
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(500, {"code": "example_failed", "message": str(exc)[:400]}) from exc
