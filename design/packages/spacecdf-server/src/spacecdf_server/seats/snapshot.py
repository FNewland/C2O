"""Read-only review snapshots (WP6, winter 2027): the class mission as it stood at the PDR.

    POST /studies/{sid}/team/snapshots   {label, at?}   instructor (stand-alone: the session owner).
                                         Without ``at``: now. With ``at`` (ISO time with offset, e.g.
                                         2027-02-22T17:30-05:00): taken by the first team read or
                                         heartbeat after that time.
    GET  /studies/{sid}/team/snapshots   the snapshots taken and scheduled

A snapshot is a copy of the whole study made with the project file (services/project_file.py:
export, then import as a new study), named "<mission> · <label> · <date>", with the same roles,
and locked: ``snapshot_of`` in its team document makes the seat guard refuse every write, the
instructor's included. The review-package export reads it like any study.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from . import store
from .service import can_assign, seat_ctx

router = APIRouter()


class SnapshotBody(BaseModel):
    label: str = Field("PDR", min_length=1, max_length=80)
    at: str | None = None


async def take(study_id: str, label: str, by: Any) -> dict[str, Any]:
    from ..routers.studies import get_study_store
    from ..services import project_file as pf
    doc = await pf.export_study(study_id, person_id=None)
    res = await pf.import_study(doc)
    new_id = res["id"]
    src = get_study_store().get(study_id)
    snap = get_study_store().get(new_id)
    stamp = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M")
    name = f"{getattr(src, 'name', study_id)} · {label} · {stamp}"
    if snap is not None:
        snap.name = name
        try:
            snap.requirements = snap.requirements.model_copy(update={"name": name})
            from ..db.study_repo import db_save_study
            await db_save_study(snap)
        except Exception:  # noqa: BLE001
            pass
    team = await store.get_team(study_id)
    copy = {k: v for k, v in team.items() if k not in ("plans", "snapshots", "requests", "hands", "timer")}
    copy["frozen"] = {"by": getattr(by, "name", "") or "schedule", "at": store.now_iso()}
    copy["snapshot_of"] = {"study_id": study_id, "label": label, "at": store.now_iso()}
    await store.save_team(new_id, copy)
    rec = {"study_id": new_id, "label": label, "name": name, "taken_at": store.now_iso(),
           "by": getattr(by, "name", "") or "schedule"}
    await store.log_event(study_id, "", by, "snapshot", label, rec)
    return rec


async def take_due(study_id: str, state: dict[str, Any]) -> bool:
    due = []
    now = datetime.now(timezone.utc)
    for s in state.get("snapshots") or []:
        if s.get("study_id") or not s.get("at"):
            continue
        try:
            at = datetime.fromisoformat(str(s["at"]).replace("Z", "+00:00"))
        except ValueError:
            continue
        if (at if at.tzinfo else at.replace(tzinfo=timezone.utc)) <= now:
            due.append(s)
    if not due:
        return False
    async with store.lock_for(study_id):
        for s in due:
            if s.get("study_id"):
                continue
            s.update(await take(study_id, s.get("label") or "PDR", None))
        await store.save_team(study_id, state)
    return True


@router.get("/studies/{study_id}/team/snapshots")
async def list_snapshots(study_id: str, request: Request) -> dict:
    from .router import _study_or_404
    _study_or_404(study_id)
    ctx = await seat_ctx(request, study_id)
    return {"snapshots": list(ctx.state.get("snapshots") or []), "snapshot_of": ctx.state.get("snapshot_of")}


@router.post("/studies/{study_id}/team/snapshots", status_code=201)
async def post_snapshot(study_id: str, body: SnapshotBody, request: Request) -> dict:
    from .router import _study_or_404
    _study_or_404(study_id)
    ctx = await seat_ctx(request, study_id)
    if not (ctx.instructor or can_assign(ctx)):
        raise HTTPException(403, {"code": "instructor_only", "message": "Only the instructor takes a review snapshot"})
    if ctx.state.get("snapshot_of"):
        raise HTTPException(409, {"code": "is_snapshot", "message": "This study is already a snapshot"})
    if body.at:
        try:
            datetime.fromisoformat(body.at.replace("Z", "+00:00"))
        except ValueError as exc:
            raise HTTPException(422, {"code": "bad_time", "message": "at must be an ISO time"}) from exc
        rec = {"label": body.label, "at": body.at, "scheduled_by": ctx.person.name, "study_id": None}
        async with store.lock_for(study_id):
            ctx.state.setdefault("snapshots", []).append(rec)
            await store.save_team(study_id, ctx.state)
        return rec
    async with store.lock_for(study_id):
        rec = await take(study_id, body.label, ctx.person)
        ctx.state.setdefault("snapshots", []).append(rec)
        await store.save_team(study_id, ctx.state)
    return rec
