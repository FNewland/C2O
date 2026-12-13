"""The create-mission choices (WP6, winter 2027). Mounted under ``/api``.

    GET  /mission-choices                      spacecraft type, orbit type, launch option: options,
                                               explanation, what each affects, textbook, video, where
                                               it can be changed again; and the choices made later
    GET  /studies/{sid}/mission/choices        the study's current values, who changed each last,
                                               compatibility warnings
    POST /studies/{sid}/mission/choice         {key, value, rationale, ai_use?}  change one choice
                                               (same path as PATCH /mission; logged as a decision)

Writes go through ``PATCH /studies/{sid}/mission`` semantics (services/mission_definition.py), so
there is one source of truth; the seat guard applies (Observers and Customers cannot change them).
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from ..services import mission_choices as mc

router = APIRouter()


@router.get("/mission-choices")
async def get_mission_choices() -> dict:
    return mc.public()


@router.get("/studies/{study_id}/mission/choices")
async def get_study_choices(study_id: str) -> dict:
    from ..seats import decision_log as dl
    from ._lookup import study_or_404
    study = study_or_404(study_id)
    cur = mc.snapshot(study.requirements)
    last: dict[str, Any] = {}
    for e in reversed(await dl.list_entries(study_id)):
        k = (e.get("data") or {}).get("key")
        if e["kind"] == "mission_choice" and k in mc.KEYS and k not in last:
            last[k] = {"by": e["person_name"], "seat_id": e["seat_id"], "ts": e["ts"], "entry_id": e["id"]}
    return {"study_id": study_id, "values": cur, "labels": {k: {lang: mc.label(k, v, lang) for lang in ("en", "fr")}
                                                           for k, v in cur.items()},
            "last_change": last, "warnings": mc.compatible(cur)}


class ChoiceBody(BaseModel):
    key: str
    value: str
    rationale: str = Field("", max_length=4000)
    ai_use: str = Field("", max_length=2000)


@router.post("/studies/{study_id}/mission/choice")
async def post_choice(study_id: str, body: ChoiceBody, request: Request) -> dict:
    """Change one early choice later in the flow (a mission-level analysis, the editor, the
    owning role). Every analysis made with the old value comes back stale."""
    from .studies import update_mission
    from ._lookup import study_or_404
    study = study_or_404(study_id)
    try:
        mc.validate(body.key, body.value)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    from ..seats.service import seat_ctx
    ctx = await seat_ctx(request, study_id)
    owner = (mc.choice(body.key) or {}).get("owner_seat")
    if ctx.enabled and not (ctx.instructor or ctx.holds(owner) or ctx.holds("team_leader")
                            or ctx.holds("systems_engineer")):
        from ..seats import config as seat_cfg
        raise HTTPException(409, {"code": "owned_by_other_seat", "owner_seat": owner,
                                  "owner_label": seat_cfg.label(owner) if owner else None,
                                  "message": "This choice belongs to another role: write a proposal"})
    patch = mc.patch_for(body.key, body.value, study.requirements.orbit.model_dump(mode="json"))
    request.state.choice_rationale = body.rationale
    request.state.choice_ai_use = body.ai_use
    out = await update_mission(study_id, patch, request)
    return {**out, "choices": mc.snapshot(study.requirements), "warnings": [*out.get("warnings", []),
                                                                           *mc.compatible(mc.snapshot(study.requirements))]}
