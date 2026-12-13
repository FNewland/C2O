"""Guided use (WP7, winter 2027): the stage the class is on, confirmed analysis inputs, closed tasks.

Mounted at ``/api/guide`` (outside ``/api/studies`` on purpose: the seat write guard would refuse
a Customer confirming an input, and the checks that apply here are made in the routes).

    GET    /api/guide/{sid}                    {stage, inputs, done, rev}
    PUT    /api/guide/{sid}/stage              {week, unlocked?}       instructor; stand-alone, who may assign
    PUT    /api/guide/{sid}/inputs/{key}       {state, value?, label?, note?}   state: defined | default_accepted
    DELETE /api/guide/{sid}/inputs/{key}
    PUT    /api/guide/{sid}/done/{task}        {role?, note?, no_decision_reason?}
    DELETE /api/guide/{sid}/done/{task}
    PUT    /api/guide/{sid}/parts/{element}    {state, owner?, due?, note?}     state: sized | decided | open
    DELETE /api/guide/{sid}/parts/{element}

Storage is one JSON file per study under ``$SPACECDF_DATA_DIR/guide/<study>.json`` (interim: see
``docs/plan_2027-01/SPACECDF_HANDOFF.md``; WP6 may take it into the model and keep this shape).

* ``stage.week`` 1 to 5 is the week of the design half of the course (ARCHITECTURE §1). A task of
  a later week is shown locked unless its week is in ``stage.unlocked``.
* ``inputs[key]``: a person said "this value is ours" (``defined``) or took the default the tool
  offered (``default_accepted``). The analyses' Run buttons read this; the server-side analysis
  routes do not (hand-off item 1).
* ``done[task]``: a role closed a task whose completion the model cannot show.
* ``parts[element]``: week 4 coverage. A subteam says of each element of its subsystem that it is
  sized, decided, or left open; an open element needs an owner and a date.
"""
from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

router = APIRouter()

WEEKS = (1, 2, 3, 4, 5)
INPUT_STATES = ("defined", "default_accepted")
PART_STATES = ("sized", "decided", "open")
_KEY_RE = re.compile(r"^[A-Za-z0-9_.:\-]{1,80}$")
_SID_RE = re.compile(r"^[A-Za-z0-9_\-]{1,64}$")
_locks: dict[str, asyncio.Lock] = {}


def _lock(study_id: str) -> asyncio.Lock:
    lk = _locks.get(study_id)
    if lk is None:
        lk = _locks[study_id] = asyncio.Lock()
    return lk


def _path(study_id: str) -> Path:
    from ..services.analysis_results import data_dir
    d = data_dir() / "guide"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{study_id}.json"


def empty_state() -> dict[str, Any]:
    return {"stage": {"week": 1, "unlocked": [], "by": "", "at": None}, "inputs": {}, "done": {}, "parts": {}, "rev": 0}


def load(study_id: str) -> dict[str, Any]:
    p = _path(study_id)
    if not p.exists():
        return empty_state()
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return empty_state()
    out = empty_state()
    if isinstance(data, dict):
        for k in ("inputs", "done", "parts"):
            if isinstance(data.get(k), dict):
                out[k] = data[k]
        if isinstance(data.get("stage"), dict):
            out["stage"].update(data["stage"])
        out["rev"] = int(data.get("rev") or 0)
    return out


def save(study_id: str, state: dict[str, Any]) -> dict[str, Any]:
    state["rev"] = int(state.get("rev") or 0) + 1
    p = _path(study_id)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(p)
    return state


def _study_or_404(study_id: str) -> None:
    if not _SID_RE.match(study_id):
        raise HTTPException(404, "Unknown study")
    from .studies import get_study_store
    if get_study_store().get(study_id) is None:
        raise HTTPException(404, f"Study {study_id} not found")


async def _ctx(request: Request, study_id: str):
    from ..seats.service import seat_ctx
    _study_or_404(study_id)
    return await seat_ctx(request, study_id)


def _deny(code: str, message: str) -> HTTPException:
    return HTTPException(403, {"code": code, "message": message})


def _may_write(ctx) -> None:
    """Anyone in a solo study; in a study with roles, a person who holds a role other than
    Observer, or the instructor."""
    if not ctx.enabled or ctx.instructor:
        return
    if not ctx.held:
        raise _deny("no_seat", "Take a role to do this")
    if ctx.active_kind == "observer":
        raise _deny("observer_read_only", "Observers have read-only access")
    if ctx.state.get("frozen"):
        raise HTTPException(423, {"code": "study_frozen", "message": "The instructor froze this study"})


def _may_set_stage(ctx) -> bool:
    from ..seats.service import can_assign
    return (not ctx.enabled) or ctx.instructor or can_assign(ctx)


async def _changed(study_id: str) -> None:
    try:
        from .ws import _broadcast_study
        await _broadcast_study(study_id, {"type": "guide_changed"})
    except Exception:  # noqa: BLE001  (no socket open is not an error)
        pass


def _who(ctx) -> dict[str, Any]:
    from ..seats.store import now_iso
    return {"by": ctx.person.name or "", "by_id": ctx.person.id, "role": ctx.active or "", "at": now_iso()}


@router.get("/{study_id}")
async def get_guide(study_id: str, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    out = load(study_id)
    out["can_set_stage"] = _may_set_stage(ctx)
    return out


class StageBody(BaseModel):
    week: int = Field(ge=1, le=5)
    unlocked: list[int] = Field(default_factory=list, max_length=5)


@router.put("/{study_id}/stage")
async def put_stage(study_id: str, body: StageBody, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    if not _may_set_stage(ctx):
        raise _deny("instructor_only", "Only the instructor sets the week the class is on")
    async with _lock(study_id):
        st = load(study_id)
        st["stage"] = {"week": body.week, "unlocked": sorted({w for w in body.unlocked if w in WEEKS and w > body.week}),
                       **{k: v for k, v in _who(ctx).items() if k in ("by", "at")}}
        save(study_id, st)
    await _changed(study_id)
    return await get_guide(study_id, request)


class InputBody(BaseModel):
    state: str
    value: Any = None
    label: str = Field(default="", max_length=200)
    note: str = Field(default="", max_length=1000)


@router.put("/{study_id}/inputs/{key}")
async def put_input(study_id: str, key: str, body: InputBody, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _may_write(ctx)
    if not _KEY_RE.match(key):
        raise HTTPException(422, "Bad input key")
    if body.state not in INPUT_STATES:
        raise HTTPException(422, f"state must be one of {', '.join(INPUT_STATES)}")
    value = body.value
    if len(json.dumps(value, default=str)) > 2000:
        raise HTTPException(413, "Value too large")
    async with _lock(study_id):
        st = load(study_id)
        st["inputs"][key] = {"state": body.state, "value": value, "label": body.label, "note": body.note, **_who(ctx)}
        save(study_id, st)
    await _changed(study_id)
    return await get_guide(study_id, request)


@router.delete("/{study_id}/inputs/{key}")
async def delete_input(study_id: str, key: str, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _may_write(ctx)
    async with _lock(study_id):
        st = load(study_id)
        if st["inputs"].pop(key, None) is not None:
            save(study_id, st)
    await _changed(study_id)
    return await get_guide(study_id, request)


class DoneBody(BaseModel):
    role: str = Field(default="", max_length=64)
    note: str = Field(default="", max_length=1000)
    no_decision_reason: str = Field(default="", max_length=1000)


@router.put("/{study_id}/done/{task}")
async def put_done(study_id: str, task: str, body: DoneBody, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _may_write(ctx)
    if not _KEY_RE.match(task):
        raise HTTPException(422, "Bad task id")
    async with _lock(study_id):
        st = load(study_id)
        who = _who(ctx)
        st["done"][task] = {**who, "role": body.role or who["role"], "note": body.note,
                            "no_decision_reason": body.no_decision_reason}
        save(study_id, st)
    await _changed(study_id)
    return await get_guide(study_id, request)


@router.delete("/{study_id}/done/{task}")
async def delete_done(study_id: str, task: str, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _may_write(ctx)
    async with _lock(study_id):
        st = load(study_id)
        if st["done"].pop(task, None) is not None:
            save(study_id, st)
    await _changed(study_id)
    return await get_guide(study_id, request)


class PartBody(BaseModel):
    state: str
    owner: str = Field(default="", max_length=120)
    due: str = Field(default="", max_length=10)
    note: str = Field(default="", max_length=1000)


@router.put("/{study_id}/parts/{element_id}")
async def put_part(study_id: str, element_id: str, body: PartBody, request: Request) -> dict:
    """Week 4 coverage of one element: sized, decided, or open with an owner and a date."""
    ctx = await _ctx(request, study_id)
    _may_write(ctx)
    if not _KEY_RE.match(element_id):
        raise HTTPException(422, "Bad element id")
    if body.state not in PART_STATES:
        raise HTTPException(422, f"state must be one of {', '.join(PART_STATES)}")
    if body.state == "open":
        if not body.owner.strip():
            raise HTTPException(422, {"code": "owner_required", "message": "An open element needs an owner"})
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", body.due):
            raise HTTPException(422, {"code": "due_required", "message": "An open element needs a date (YYYY-MM-DD)"})
    async with _lock(study_id):
        st = load(study_id)
        st["parts"][element_id] = {"state": body.state, "owner": body.owner.strip(), "due": body.due if body.state == "open" else "",
                                   "note": body.note, **_who(ctx)}
        save(study_id, st)
    await _changed(study_id)
    return await get_guide(study_id, request)


@router.delete("/{study_id}/parts/{element_id}")
async def delete_part(study_id: str, element_id: str, request: Request) -> dict:
    ctx = await _ctx(request, study_id)
    _may_write(ctx)
    async with _lock(study_id):
        st = load(study_id)
        if st["parts"].pop(element_id, None) is not None:
            save(study_id, st)
    await _changed(study_id)
    return await get_guide(study_id, request)


# ─── server-side gate on analysis runs ──────────────────────────────────────────

#: Required inputs per analysis: the same lists as frontend/src/guide/gating.ts ANALYSES[*].required
#: (tests/test_guide_logic.py compares the two).
_BUDGETS = [f"budget.{d}" for d in ("payload", "power", "aocs", "ttc", "obc", "thermal", "structure", "propulsion")]
REQUIRED_INPUTS: dict[str, list[str]] = {
    "design_loop": ["mission.class", "mission.lifetime", "mission.mass_limit", "orbit", "payload.resources"],
    "mission_simulation": ["orbit", "modes", "budget.power"],
    "ground_segment": ["orbit", "ground.stations", "payload.resources"],
    "physics": ["orbit", *_BUDGETS],
    "vv": ["requirements.thresholds"],
    "fmeca": ["components"],
}
_RUN_RE = re.compile(r"^/api/studies/([^/]+)/analyses/([a-z_]+)/run/?$")
_LOOP_RE = re.compile(r"^/api/design/([^/]+)/run/?$")


def guided_enforced() -> bool:
    """``SPACECDF_GUIDED=1``: the server refuses an analysis run whose required inputs nobody has
    confirmed. Off by default (scripts, tests and studies made before the guided flow)."""
    import os
    return os.environ.get("SPACECDF_GUIDED", "").strip().lower() in ("1", "true", "yes", "on")


def missing_inputs(study_id: str, analysis: str) -> list[str]:
    """Required inputs of ``analysis`` that no person has confirmed or accepted a default for.
    (A value changed after its confirmation is caught in the browser, which holds the values.)"""
    acks = load(study_id).get("inputs") or {}
    return [k for k in REQUIRED_INPUTS.get(analysis, []) if (acks.get(k) or {}).get("state") not in INPUT_STATES]


class GuideGate:
    """ASGI middleware: 409 ``inputs_missing`` on POST …/analyses/{analysis}/run and
    /api/design/{study}/run while required inputs are not defined (only when enforced)."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope.get("type") == "http" and scope.get("method") == "POST" and guided_enforced():
            path = scope.get("path") or ""
            m = _RUN_RE.match(path)
            sid, analysis = (m.group(1), m.group(2)) if m else (None, None)
            if not m:
                m2 = _LOOP_RE.match(path)
                if m2:
                    sid, analysis = m2.group(1), "design_loop"
            if sid and analysis in REQUIRED_INPUTS and _SID_RE.match(sid):
                miss = missing_inputs(sid, analysis)
                if miss:
                    body = json.dumps({"detail": {"code": "inputs_missing", "analysis": analysis, "missing": miss,
                                                  "message": "Required inputs are not defined yet: " + ", ".join(miss)}}).encode()
                    await send({"type": "http.response.start", "status": 409,
                                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
                    await send({"type": "http.response.body", "body": body})
                    return
        await self.app(scope, receive, send)
